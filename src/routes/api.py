from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify,
)
from models import db
from models.user import User
from models.scene import Scene, ChatMessage
from datetime import datetime
import json

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/scenes", methods=["GET"])
def get_scenes():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "未登录"}), 401
    scenes = Scene.query.filter_by(user_id=user_id).all()
    scenes_data = []
    for scene in scenes:
        scenes_data.append(
            {
                "id": scene.id,
                "name": scene.name,
                "tags": scene.tags,
                "description": scene.description,
                "created_at": scene.created_at.isoformat(),
                "updated_at": scene.updated_at.isoformat(),
            }
        )
    return jsonify({"scenes": scenes_data})


@api_bp.route("/scenes", methods=["POST"])
def create_scene():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "未登录"}), 401
    data = request.get_json()
    if not data or not data.get("name"):
        return jsonify({"error": "场景名称不能为空"}), 400
    new_scene = Scene(
        name=data.get("name"),
        tags=data.get("tags", ""),
        description=data.get("description", ""),
        reply_example=data.get("reply_example", ""),
        user_id=user_id,
    )
    db.session.add(new_scene)
    db.session.commit()
    return (
        jsonify(
            {"id": new_scene.id, "name": new_scene.name, "message": "场景创建成功"}
        ),
        201,
    )


@api_bp.route("/scenes/<int:scene_id>", methods=["GET"])
def get_scene(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "未登录"}), 401
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        return jsonify({"error": "场景不存在或无权访问"}), 404
    return jsonify(
        {
            "id": scene.id,
            "name": scene.name,
            "tags": scene.tags,
            "description": scene.description,
            "reply_example": scene.reply_example,
            "created_at": scene.created_at.isoformat(),
            "updated_at": scene.updated_at.isoformat(),
        }
    )


@api_bp.route("/scenes/<int:scene_id>", methods=["PUT"])
def update_scene(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "未登录"}), 401
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        return jsonify({"error": "场景不存在或无权访问"}), 404
    data = request.get_json()
    if not data:
        return jsonify({"error": "无效的请求数据"}), 400
    if "name" in data:
        scene.name = data["name"]
    if "tags" in data:
        scene.tags = data["tags"]
    if "description" in data:
        scene.description = data["description"]
    if "reply_example" in data:
        scene.reply_example = data["reply_example"]
    scene.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({"id": scene.id, "name": scene.name, "message": "场景更新成功"})


@api_bp.route("/scenes/<int:scene_id>", methods=["DELETE"])
def delete_scene(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "未登录"}), 401
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        return jsonify({"error": "场景不存在或无权访问"}), 404
    db.session.delete(scene)
    db.session.commit()
    return jsonify({"message": "场景删除成功"})


@api_bp.route("/scenes/<int:scene_id>/messages", methods=["GET"])
def get_messages(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "未登录"}), 401
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        return jsonify({"error": "场景不存在或无权访问"}), 404
    messages = (
        ChatMessage.query.filter_by(scene_id=scene_id)
        .order_by(ChatMessage.timestamp)
        .all()
    )
    messages_data = []
    for msg in messages:
        messages_data.append(
            {
                "id": msg.id,
                "sender_type": msg.sender_type,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
            }
        )
    return jsonify({"messages": messages_data})


@api_bp.route("/scenes/<int:scene_id>/messages", methods=["POST"])
def send_message(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "未登录"}), 401
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        return jsonify({"error": "场景不存在或无权访问"}), 404
    data = request.get_json()
    if not data or not data.get("content"):
        return jsonify({"error": "消息内容不能为空"}), 400
    user_message = ChatMessage(
        scene_id=scene_id, sender_type="user", content=data.get("content")
    )
    db.session.add(user_message)
    db.session.commit()
    recent_messages = (
        ChatMessage.query.filter_by(scene_id=scene_id)
        .order_by(ChatMessage.timestamp.desc())
        .limit(10)
        .all()
    )
    recent_messages.reverse()
    conversation_context = []
    for msg in recent_messages[:-1]:
        sender = "用户" if msg.sender_type == "user" else f"{scene.name}"
        conversation_context.append(f"{sender}: {msg.content}")
    from services.metamind_service import metamind_service

    processing_result = metamind_service.process_message(
        user_message=data.get("content"),
        conversation_context=conversation_context,
        user_id=str(user_id),
        scene_id=scene_id,
    )
    ai_response = processing_result.get("response", "抱歉，我现在无法回复您的消息。")
    ai_message = ChatMessage(
        scene_id=scene_id,
        sender_type="ai",
        content=ai_response,
        processing_details=processing_result.get("metamind_details"),
    )
    db.session.add(ai_message)
    db.session.commit()
    response_data = {
        "user_message": {
            "id": user_message.id,
            "content": user_message.content,
            "timestamp": user_message.timestamp.isoformat(),
        },
        "ai_message": {
            "id": ai_message.id,
            "content": ai_message.content,
            "timestamp": ai_message.timestamp.isoformat(),
        },
    }
    if data.get("debug") or request.args.get("debug"):
        response_data["metamind_debug"] = processing_result
    return jsonify(response_data)


@api_bp.route("/scenes/<int:scene_id>/messages", methods=["DELETE"])
def clear_messages(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "未登录"}), 401
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        return jsonify({"error": "场景不存在或无权访问"}), 404
    ChatMessage.query.filter_by(scene_id=scene_id).delete()
    db.session.commit()
    from services.metamind_service import metamind_service

    metamind_service.clear_user_memory(str(user_id), scene_id)
    return jsonify({"message": "聊天记录已清空"})


@api_bp.route("/metamind/health", methods=["GET"])
def metamind_health():
    from services.metamind_service import metamind_service

    health_status = metamind_service.health_check()
    return jsonify(health_status)


@api_bp.route("/metamind/memory/<int:scene_id>", methods=["GET"])
def get_metamind_memory(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "未登录"}), 401
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        return jsonify({"error": "场景不存在或无权访问"}), 404
    from services.metamind_service import metamind_service

    memory_summary = metamind_service.get_user_memory_summary(str(user_id), scene_id)
    return jsonify({"scene_id": scene_id, "memory": memory_summary})


@api_bp.route("/metamind/memory/<int:scene_id>", methods=["DELETE"])
def clear_metamind_memory(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "未登录"}), 401
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        return jsonify({"error": "场景不存在或无权访问"}), 404
    from services.metamind_service import metamind_service

    success = metamind_service.clear_user_memory(str(user_id), scene_id)
    if success:
        return jsonify({"message": "用户记忆已清除"})
    else:
        return jsonify({"error": "清除记忆失败"}), 500


@api_bp.route("/scenes/<int:scene_id>/messages/clear", methods=["POST"])
def clear_chat_history(scene_id):
    return clear_messages(scene_id)
