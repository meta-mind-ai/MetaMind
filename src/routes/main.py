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

main_bp = Blueprint("main", __name__)


@main_bp.route("/", methods=["GET"])
def index():
    return redirect(url_for("main.login"))


@main_bp.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        user = User.query.filter_by(username=username).first()
        if user:
            session["user_id"] = user.id
            if user.setup_completed:
                return redirect(url_for("main.dashboard"))
            else:
                return redirect(url_for("main.welcome"))
        else:
            new_user = User(username=username)
            db.session.add(new_user)
            db.session.commit()
            session["user_id"] = new_user.id
            return redirect(url_for("main.welcome"))
    return render_template("login.html", error=error)


@main_bp.route("/welcome", methods=["GET", "POST"])
def welcome():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.login"))
    if request.method == "POST":
        user_type = request.form.get("user_type")
        user = User.query.get(user_id)
        if user:
            user.user_type = user_type
            db.session.commit()
        return redirect(url_for("main.use_case"))
    return render_template("welcome.html")


@main_bp.route("/use-case", methods=["GET", "POST"])
def use_case():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.login"))
    if request.method == "POST":
        use_case = request.form.get("use_case")
        company_name = request.form.get("company_name")
        user = User.query.get(user_id)
        if user:
            user.company_name = company_name
            user.use_case = use_case
            user.setup_completed = True
            db.session.commit()
        return redirect(url_for("main.dashboard"))
    return render_template("use_case.html")


@main_bp.route("/dashboard")
def dashboard():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.login"))
    user = User.query.get(user_id)
    if not user:
        return redirect(url_for("main.login"))
    if not user.setup_completed:
        return redirect(url_for("main.welcome"))
    scenes = Scene.query.filter_by(user_id=user_id).all()
    return render_template("dashboard.html", user=user, scenes=scenes)


@main_bp.route("/scene/create", methods=["GET", "POST"])
def create_scene():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.login"))
    if request.method == "POST":
        name = request.form.get("name")
        tags = request.form.get("tags")
        description = request.form.get("description")
        reply_example = request.form.get("reply_example")
        if not name:
            flash("场景名称不能为空", "error")
            return redirect(url_for("main.create_scene"))
        new_scene = Scene(
            name=name,
            tags=tags,
            description=description,
            reply_example=reply_example,
            user_id=user_id,
        )
        db.session.add(new_scene)
        db.session.commit()
        flash("场景创建成功", "success")
        return redirect(url_for("main.dashboard"))
    return render_template("create_scene.html")


@main_bp.route("/scene/<int:scene_id>")
def view_scene(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.login"))
    user = User.query.get(user_id)
    if not user:
        return redirect(url_for("main.login"))
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        flash("场景不存在或无权访问", "error")
        return redirect(url_for("main.dashboard"))
    scenes = (
        Scene.query.filter_by(user_id=user_id).order_by(Scene.created_at.desc()).all()
    )
    messages = (
        ChatMessage.query.filter_by(scene_id=scene_id)
        .order_by(ChatMessage.timestamp)
        .all()
    )
    return render_template(
        "scene_chat.html", scene=scene, scenes=scenes, messages=messages, user=user
    )


@main_bp.route("/scene/<int:scene_id>/edit", methods=["GET", "POST"])
def edit_scene(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.login"))
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        flash("场景不存在或无权访问", "error")
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        name = request.form.get("name")
        tags = request.form.get("tags")
        description = request.form.get("description")
        reply_example = request.form.get("reply_example")
        if not name:
            flash("场景名称不能为空", "error")
            return redirect(url_for("main.edit_scene", scene_id=scene_id))
        scene.name = name
        scene.tags = tags
        scene.description = description
        scene.reply_example = reply_example
        db.session.commit()
        flash("场景更新成功", "success")
        return redirect(url_for("main.view_scene", scene_id=scene_id))
    return render_template("edit_scene.html", scene=scene)


@main_bp.route("/scene/<int:scene_id>/delete", methods=["POST"])
def delete_scene(scene_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.login"))
    scene = Scene.query.filter_by(id=scene_id, user_id=user_id).first()
    if not scene:
        flash("场景不存在或无权访问", "error")
        return redirect(url_for("main.dashboard"))
    db.session.delete(scene)
    db.session.commit()
    flash("场景删除成功", "success")
    return redirect(url_for("main.dashboard"))


@main_bp.route("/settings")
def settings():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.login"))
    user = User.query.get(user_id)
    if not user:
        return redirect(url_for("main.login"))
    return render_template("settings.html", user=user)


@main_bp.route("/update_profile", methods=["POST"])
def update_profile():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.login"))
    user = User.query.get(user_id)
    if not user:
        return redirect(url_for("main.login"))
    username = request.form.get("username")
    company_name = request.form.get("company_name")
    user_type = request.form.get("user_type")
    use_case = request.form.get("use_case")
    if username:
        user.username = username
    if company_name:
        user.company_name = company_name
    if user_type:
        user.user_type = user_type
    if use_case:
        user.use_case = use_case
    db.session.commit()
    flash("个人资料更新成功", "success")
    return redirect(url_for("main.settings"))


@main_bp.route("/update_preferences", methods=["POST"])
def update_preferences():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.login"))
    user = User.query.get(user_id)
    if not user:
        return redirect(url_for("main.login"))
    theme = request.form.get("theme", "light")
    if hasattr(user, "theme"):
        user.theme = theme
    notifications_new_message = "notifications_new_message" in request.form
    notifications_updates = "notifications_updates" in request.form
    notifications_tips = "notifications_tips" in request.form
    if hasattr(user, "notifications_new_message"):
        user.notifications_new_message = notifications_new_message
    if hasattr(user, "notifications_updates"):
        user.notifications_updates = notifications_updates
    if hasattr(user, "notifications_tips"):
        user.notifications_tips = notifications_tips
    db.session.commit()
    flash("偏好设置更新成功", "success")
    return redirect(url_for("main.settings"))


@main_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("main.login"))
