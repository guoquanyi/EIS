import json
import hashlib
import os
import re
import secrets
import sqlite3
from collections import Counter
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DB_PATH = Path(os.getenv("DB_PATH", str(BASE_DIR / "data.db")))
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "wellingtonyolov5")

SEED_TEACHERS = [
    ("卜方玲", "信息与通信工程系"),
    ("陈景东", "信息与通信工程系"),
    ("陈聪", "信息与通信工程系"),
    ("陈健", "信息与通信工程系"),
    ("陈琪美", "信息与通信工程系"),
    ("代永红", "信息与通信工程系"),
    ("杜优", "信息与通信工程系"),
    ("高洵", "信息与通信工程系"),
    ("何楚", "信息与通信工程系"),
    ("贺晓帆", "信息与通信工程系"),
    ("黄公平", "信息与通信工程系"),
    ("胡钰林", "信息与通信工程系"),
    ("江昊", "信息与通信工程系"),
    ("雷俊锋", "信息与通信工程系"),
    ("李梓卓", "信息与通信工程系"),
    ("李德识", "信息与通信工程系"),
    ("李立", "信息与通信工程系"),
    ("卢昕", "信息与通信工程系"),
    ("梅晓光", "信息与通信工程系"),
    ("茹国宝", "信息与通信工程系"),
    ("孙涛", "信息与通信工程系"),
    ("田应伟", "信息与通信工程系"),
    ("王才军", "信息与通信工程系"),
    ("王文伟", "信息与通信工程系"),
    ("吴静", "信息与通信工程系"),
    ("肖进胜", "信息与通信工程系"),
    ("徐新", "信息与通信工程系"),
    ("杨珺", "信息与通信工程系"),
    ("杨剑锋", "信息与通信工程系"),
    ("杨静", "信息与通信工程系"),
    ("杨文", "信息与通信工程系"),
    ("易本顺", "信息与通信工程系"),
    ("余淮", "信息与通信工程系"),
    ("于秋则", "信息与通信工程系"),
    ("曾园园", "信息与通信工程系"),
    ("张浩", "信息与通信工程系"),
    ("张海剑", "信息与通信工程系"),
    ("张健", "信息与通信工程系"),
    ("郑宏", "信息与通信工程系"),
    ("周浩", "信息与通信工程系"),
    ("周建国", "信息与通信工程系"),
    ("朱尧", "信息与通信工程系"),
    ("鄢煜尘", "信息与通信工程系"),
    ("曹小毛", "电子科学与技术系"),
    ("程丰", "电子科学与技术系"),
    ("陈晶", "电子科学与技术系"),
    ("陈小莉", "电子科学与技术系"),
    ("陈泽宗", "电子科学与技术系"),
    ("邓华", "电子科学与技术系"),
    ("丁凡", "电子科学与技术系"),
    ("范赐恩", "电子科学与技术系"),
    ("耿学贤", "电子科学与技术系"),
    ("龚威", "电子科学与技术系"),
    ("龚子平", "电子科学与技术系"),
    ("贺赛先", "电子科学与技术系"),
    ("柯贤文", "电子科学与技术系"),
    ("梁国镇", "电子科学与技术系"),
    ("李松", "电子科学与技术系"),
    ("刘芮", "电子科学与技术系"),
    ("刘刚", "电子科学与技术系"),
    ("刘兴海", "电子科学与技术系"),
    ("刘勇", "电子科学与技术系"),
    ("李仲阳", "电子科学与技术系"),
    ("李子乐", "电子科学与技术系"),
    ("罗义军", "电子科学与技术系"),
    ("马跃", "电子科学与技术系"),
    ("梅天灿", "电子科学与技术系"),
    ("缪庆元", "电子科学与技术系"),
    ("祁昶", "电子科学与技术系"),
    ("饶云华", "电子科学与技术系"),
    ("单欣", "电子科学与技术系"),
    ("时阳阳", "电子科学与技术系"),
    ("陶维亮", "电子科学与技术系"),
    ("田昕", "电子科学与技术系"),
    ("万帅", "电子科学与技术系"),
    ("王刚", "电子科学与技术系"),
    ("王泉德", "电子科学与技术系"),
    ("王晓艳", "电子科学与技术系"),
    ("万显荣", "电子科学与技术系"),
    ("魏儒义", "电子科学与技术系"),
    ("吴思滔", "电子科学与技术系"),
    ("吴琼水", "电子科学与技术系"),
    ("徐逢秋", "电子科学与技术系"),
    ("许贤泽", "电子科学与技术系"),
    ("杨坚", "电子科学与技术系"),
    ("颜佳", "电子科学与技术系"),
    ("叶双莉", "电子科学与技术系"),
    ("易建新", "电子科学与技术系"),
    ("余长明", "电子科学与技术系"),
    ("曾永全", "电子科学与技术系"),
    ("张天", "电子科学与技术系"),
    ("赵晨", "电子科学与技术系"),
    ("赵小红", "电子科学与技术系"),
    ("郑国兴", "电子科学与技术系"),
    ("周辉", "电子科学与技术系"),
    ("周军", "电子科学与技术系"),
    ("曹华伟", "教学与实验中心"),
    ("陈旻哲", "教学与实验中心"),
    ("金伟正", "教学与实验中心"),
    ("刘彦飞", "教学与实验中心"),
    ("石新智", "教学与实验中心"),
    ("石岩", "教学与实验中心"),
    ("王春林", "教学与实验中心"),
    ("王敏", "教学与实验中心"),
    ("王琦", "教学与实验中心"),
    ("魏乐惠", "教学与实验中心"),
    ("向雨琰", "教学与实验中心"),
    ("谢银波", "教学与实验中心"),
    ("杨光义", "教学与实验中心"),
    ("张望先", "教学与实验中心"),
    ("张铮", "教学与实验中心"),
    ("赵久瑞", "教学与实验中心"),
    ("赵雪", "教学与实验中心"),
    ("周立青", "教学与实验中心"),
    ("邹炼", "教学与实验中心"),
    ("柴婧婷", "机关"),
    ("常懿心", "机关"),
    ("陈梁", "机关"),
    ("郭俊华", "机关"),
    ("郭永军", "机关"),
    ("雷纺", "机关"),
    ("李海波", "机关"),
    ("李琳", "机关"),
    ("李婷", "机关"),
    ("史诗阳", "机关"),
    ("隋竹翠", "机关"),
    ("王蔡华", "机关"),
    ("王存", "机关"),
    ("王睿卿", "机关"),
    ("谢林君", "机关"),
    ("许智理", "机关"),
    ("徐闯", "机关"),
    ("杨朝乾", "机关"),
    ("杨慧", "机关"),
    ("杨志", "机关"),
    ("余茜蒙", "机关"),
    ("张双玉", "机关"),
    ("周红智", "机关"),
]


def sync_seed_teachers(cur):
    for name, department in SEED_TEACHERS:
        cur.execute("SELECT id, department FROM teachers WHERE name = ?", (name,))
        row = cur.fetchone()
        if not row:
            cur.execute("INSERT INTO teachers(name, department) VALUES (?, ?)", (name, department))
            continue
        if (row["department"] or "") != department:
            cur.execute("UPDATE teachers SET department = ? WHERE id = ?", (department, row["id"]))


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            department TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_id INTEGER NOT NULL,
            review_type TEXT NOT NULL DEFAULT 'mentor' CHECK (review_type IN ('course', 'mentor')),
            course_name TEXT,
            self_grade REAL,
            is_suspicious INTEGER NOT NULL DEFAULT 0 CHECK (is_suspicious IN (0, 1)),
            overall_score INTEGER NOT NULL CHECK (overall_score BETWEEN 1 AND 5),
            teaching_score INTEGER NOT NULL CHECK (teaching_score BETWEEN 1 AND 5),
            workload_score INTEGER NOT NULL CHECK (workload_score BETWEEN 1 AND 5),
            difficulty_score INTEGER NOT NULL CHECK (difficulty_score BETWEEN 1 AND 5),
            comment TEXT NOT NULL,
            nickname TEXT NOT NULL DEFAULT '匿名用户',
            created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE CASCADE
        )
        """
    )

    cur.execute("PRAGMA table_info(reviews)")
    review_columns = {row["name"] for row in cur.fetchall()}
    if "review_type" not in review_columns:
        cur.execute("ALTER TABLE reviews ADD COLUMN review_type TEXT NOT NULL DEFAULT 'mentor'")
    if "course_name" not in review_columns:
        cur.execute("ALTER TABLE reviews ADD COLUMN course_name TEXT")
    if "self_grade" not in review_columns:
        cur.execute("ALTER TABLE reviews ADD COLUMN self_grade REAL")
    if "is_suspicious" not in review_columns:
        cur.execute("ALTER TABLE reviews ADD COLUMN is_suspicious INTEGER NOT NULL DEFAULT 0")

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS review_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            review_id INTEGER NOT NULL,
            score INTEGER NOT NULL CHECK (score BETWEEN 1 AND 5),
            message TEXT NOT NULL,
            nickname TEXT NOT NULL DEFAULT '匿名用户',
            created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (review_id) REFERENCES reviews(id) ON DELETE CASCADE
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('user', 'admin')),
            created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
    )

    sync_seed_teachers(cur)
    cur.execute(
        """
        INSERT INTO users(username, password_hash, role)
        VALUES (?, ?, 'admin')
        ON CONFLICT(username) DO UPDATE SET password_hash = excluded.password_hash, role = 'admin'
        """,
        (ADMIN_USERNAME, hash_password(ADMIN_PASSWORD)),
    )

    conn.commit()
    conn.close()


def to_dict(row):
    return dict(row) if row else None


class AppHandler(BaseHTTPRequestHandler):
    server_version = "TeacherReviewServer/1.0"

    def _json_response(self, payload, status=HTTPStatus.OK, headers=None):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        if headers:
            for key, value in headers.items():
                self.send_header(key, value)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _text_response(self, text, status=HTTPStatus.OK):
        body = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        try:
            return json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            return None

    def _parse_cookies(self):
        raw = self.headers.get("Cookie", "")
        result = {}
        for item in raw.split(";"):
            if "=" not in item:
                continue
            key, value = item.strip().split("=", 1)
            result[key] = value
        return result

    def _get_current_user(self, cur):
        token = self._parse_cookies().get("sid")
        if not token:
            return None
        cur.execute(
            """
            SELECT u.id, u.username, u.role
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token = ?
            """,
            (token,),
        )
        return to_dict(cur.fetchone())

    def _require_login(self, cur):
        user = self._get_current_user(cur)
        if not user:
            self._json_response({"error": "请先登录"}, HTTPStatus.UNAUTHORIZED)
            return None
        return user

    def _require_admin(self, cur):
        user = self._require_login(cur)
        if not user:
            return None
        if user["role"] != "admin":
            self._json_response({"error": "仅管理员可操作"}, HTTPStatus.FORBIDDEN)
            return None
        return user

    def _serve_static(self, path):
        if path == "/":
            file_path = STATIC_DIR / "index.html"
        else:
            file_path = (STATIC_DIR / path.lstrip("/")).resolve()

        if not str(file_path).startswith(str(STATIC_DIR.resolve())):
            self._text_response("Forbidden", HTTPStatus.FORBIDDEN)
            return

        if not file_path.exists() or not file_path.is_file():
            self._text_response("Not Found", HTTPStatus.NOT_FOUND)
            return

        mime_map = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
        }
        content_type = mime_map.get(file_path.suffix.lower(), "application/octet-stream")
        body = file_path.read_bytes()

        self.send_response(HTTPStatus.OK)
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/"):
            self.handle_api_get(path, parse_qs(parsed.query))
            return

        self._serve_static(path)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if not path.startswith("/api/"):
            self._text_response("Not Found", HTTPStatus.NOT_FOUND)
            return
        self.handle_api_post(path)

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if not path.startswith("/api/"):
            self._text_response("Not Found", HTTPStatus.NOT_FOUND)
            return
        self.handle_api_delete(path)

    def handle_api_get(self, path, query):
        conn = get_conn()
        cur = conn.cursor()

        try:
            if path == "/api/auth/me":
                user = self._get_current_user(cur)
                self._json_response({"user": user})
                return

            if path == "/api/teachers":
                user = self._require_login(cur)
                if not user:
                    return
                cur.execute(
                    """
                    SELECT
                        t.id,
                        t.name,
                        t.department,
                        COUNT(r.id) AS review_count,
                        ROUND(AVG(r.overall_score), 2) AS avg_score,
                        GROUP_CONCAT(DISTINCT CASE WHEN r.review_type = 'course' THEN r.course_name END) AS course_names
                    FROM teachers t
                    LEFT JOIN reviews r ON r.teacher_id = t.id
                    GROUP BY t.id
                    ORDER BY
                        CASE t.department
                            WHEN '信息与通信工程系' THEN 0
                            WHEN '电子科学与技术系' THEN 1
                            WHEN '教学与实验中心' THEN 2
                            WHEN '机关' THEN 3
                            ELSE 99
                        END,
                        t.name
                    """
                )
                data = [to_dict(row) for row in cur.fetchall()]
                self._json_response({"teachers": data})
                return

            if path == "/api/overview":
                user = self._require_login(cur)
                if not user:
                    return
                cur.execute("SELECT COUNT(*) AS v FROM teachers")
                teacher_count = cur.fetchone()["v"]
                cur.execute("SELECT COUNT(*) AS v FROM reviews")
                review_count = cur.fetchone()["v"]
                cur.execute("SELECT ROUND(AVG(overall_score), 2) AS v FROM reviews")
                avg_all = cur.fetchone()["v"]
                cur.execute(
                    """
                    SELECT t.name, ROUND(AVG(r.overall_score), 2) AS avg_score, COUNT(r.id) AS review_count
                    FROM teachers t
                    JOIN reviews r ON r.teacher_id = t.id
                    GROUP BY t.id
                    HAVING COUNT(r.id) >= 1
                    ORDER BY avg_score DESC, review_count DESC
                    LIMIT 1
                    """
                )
                top_teacher = to_dict(cur.fetchone())
                self._json_response(
                    {
                        "teacher_count": teacher_count,
                        "review_count": review_count,
                        "avg_overall_score": avg_all,
                        "top_teacher": top_teacher,
                    }
                )
                return

            if path == "/api/admin/reviews/recent":
                user = self._require_admin(cur)
                if not user:
                    return
                cur.execute(
                    """
                    SELECT
                        r.id,
                        r.review_type,
                        r.course_name,
                        r.self_grade,
                        r.is_suspicious,
                        r.overall_score,
                        r.comment,
                        r.nickname,
                        r.created_at,
                        t.id AS teacher_id,
                        t.name AS teacher_name
                    FROM reviews r
                    JOIN teachers t ON t.id = r.teacher_id
                    ORDER BY r.created_at DESC, r.id DESC
                    LIMIT 120
                    """
                )
                rows = [to_dict(row) for row in cur.fetchall()]
                self._json_response({"reviews": rows})
                return

            m = re.fullmatch(r"/api/teachers/(\d+)", path)
            if m:
                user = self._require_login(cur)
                if not user:
                    return
                teacher_id = int(m.group(1))
                cur.execute("SELECT * FROM teachers WHERE id = ?", (teacher_id,))
                teacher = to_dict(cur.fetchone())
                if not teacher:
                    self._json_response({"error": "Teacher not found"}, HTTPStatus.NOT_FOUND)
                    return
                self._json_response({"teacher": teacher})
                return

            m = re.fullmatch(r"/api/teachers/(\d+)/reviews", path)
            if m:
                user = self._require_login(cur)
                if not user:
                    return
                teacher_id = int(m.group(1))
                cur.execute(
                    """
                    SELECT
                        r.*,
                        COUNT(f.id) AS feedback_count,
                        ROUND(AVG(f.score), 2) AS feedback_avg_score
                    FROM reviews r
                    LEFT JOIN review_feedback f ON f.review_id = r.id
                    WHERE r.teacher_id = ?
                    GROUP BY r.id
                    ORDER BY r.created_at DESC
                    """,
                    (teacher_id,),
                )
                reviews = [to_dict(row) for row in cur.fetchall()]
                self._json_response({"reviews": reviews})
                return

            m = re.fullmatch(r"/api/reviews/(\d+)/feedback", path)
            if m:
                user = self._require_login(cur)
                if not user:
                    return
                review_id = int(m.group(1))
                cur.execute(
                    """
                    SELECT *
                    FROM review_feedback
                    WHERE review_id = ?
                    ORDER BY created_at DESC
                    """,
                    (review_id,),
                )
                feedback = [to_dict(row) for row in cur.fetchall()]
                self._json_response({"feedback": feedback})
                return

            m = re.fullmatch(r"/api/teachers/(\d+)/stats", path)
            if m:
                user = self._require_login(cur)
                if not user:
                    return
                teacher_id = int(m.group(1))
                cur.execute("SELECT id, name FROM teachers WHERE id = ?", (teacher_id,))
                teacher = cur.fetchone()
                if not teacher:
                    self._json_response({"error": "Teacher not found"}, HTTPStatus.NOT_FOUND)
                    return

                cur.execute(
                    """
                    SELECT
                        COUNT(*) AS review_count,
                        SUM(CASE WHEN review_type = 'course' THEN 1 ELSE 0 END) AS course_review_count,
                        SUM(CASE WHEN review_type = 'mentor' THEN 1 ELSE 0 END) AS mentor_review_count,
                        ROUND(AVG(CASE WHEN review_type = 'course' THEN self_grade END), 2) AS avg_course_self_grade,
                        ROUND(AVG(overall_score), 2) AS avg_overall,
                        ROUND(AVG(teaching_score), 2) AS avg_teaching,
                        ROUND(AVG(workload_score), 2) AS avg_workload,
                        ROUND(AVG(difficulty_score), 2) AS avg_difficulty
                    FROM reviews
                    WHERE teacher_id = ?
                    """,
                    (teacher_id,),
                )
                summary = to_dict(cur.fetchone())

                cur.execute(
                    """
                    SELECT overall_score, COUNT(*) AS cnt
                    FROM reviews
                    WHERE teacher_id = ?
                    GROUP BY overall_score
                    ORDER BY overall_score
                    """,
                    (teacher_id,),
                )
                dist_raw = {row["overall_score"]: row["cnt"] for row in cur.fetchall()}
                distribution = [{"score": s, "count": dist_raw.get(s, 0)} for s in range(1, 6)]

                cur.execute(
                    """
                    SELECT strftime('%Y-%m', created_at) AS month, ROUND(AVG(overall_score), 2) AS avg_score, COUNT(*) AS count
                    FROM reviews
                    WHERE teacher_id = ?
                    GROUP BY month
                    ORDER BY month DESC
                    LIMIT 6
                    """,
                    (teacher_id,),
                )
                trend = [to_dict(row) for row in cur.fetchall()]
                trend.reverse()

                cur.execute(
                    """
                    SELECT COUNT(f.id) AS feedback_count, ROUND(AVG(f.score), 2) AS avg_feedback_score
                    FROM reviews r
                    LEFT JOIN review_feedback f ON f.review_id = r.id
                    WHERE r.teacher_id = ?
                    """,
                    (teacher_id,),
                )
                engagement = to_dict(cur.fetchone())

                cur.execute("SELECT comment FROM reviews WHERE teacher_id = ?", (teacher_id,))
                comments = [row["comment"] for row in cur.fetchall() if row["comment"]]
                keywords = extract_keywords(comments)

                self._json_response(
                    {
                        "teacher": to_dict(teacher),
                        "summary": summary,
                        "distribution": distribution,
                        "trend": trend,
                        "engagement": engagement,
                        "keywords": keywords,
                    }
                )
                return

            self._json_response({"error": "Not found"}, HTTPStatus.NOT_FOUND)
        finally:
            conn.close()

    def handle_api_post(self, path):
        body = self._read_json_body()
        if body is None:
            self._json_response({"error": "Invalid JSON"}, HTTPStatus.BAD_REQUEST)
            return

        conn = get_conn()
        cur = conn.cursor()

        try:
            if path == "/api/auth/register":
                username = str(body.get("username", "")).strip()
                password = str(body.get("password", "")).strip()
                if len(username) < 2:
                    self._json_response({"error": "用户名至少2位"}, HTTPStatus.BAD_REQUEST)
                    return
                if len(password) < 6:
                    self._json_response({"error": "密码至少6位"}, HTTPStatus.BAD_REQUEST)
                    return
                cur.execute("SELECT id FROM users WHERE username = ?", (username,))
                if cur.fetchone():
                    self._json_response({"error": "用户名已存在"}, HTTPStatus.BAD_REQUEST)
                    return
                cur.execute(
                    "INSERT INTO users(username, password_hash, role) VALUES (?, ?, 'user')",
                    (username, hash_password(password)),
                )
                conn.commit()
                self._json_response({"ok": True}, HTTPStatus.CREATED)
                return

            if path == "/api/auth/login":
                username = str(body.get("username", "")).strip()
                password = str(body.get("password", "")).strip()
                role = str(body.get("role", "")).strip() or "user"
                if role not in {"user", "admin"}:
                    self._json_response({"error": "登录类型无效"}, HTTPStatus.BAD_REQUEST)
                    return
                cur.execute(
                    "SELECT id, username, password_hash, role FROM users WHERE username = ?",
                    (username,),
                )
                user = cur.fetchone()
                if not user or user["password_hash"] != hash_password(password):
                    self._json_response({"error": "用户名或密码错误"}, HTTPStatus.UNAUTHORIZED)
                    return
                if role != user["role"]:
                    self._json_response({"error": "账号类型不匹配"}, HTTPStatus.FORBIDDEN)
                    return
                token = secrets.token_urlsafe(32)
                cur.execute("INSERT INTO sessions(token, user_id) VALUES (?, ?)", (token, user["id"]))
                conn.commit()
                self._json_response(
                    {"ok": True, "user": {"id": user["id"], "username": user["username"], "role": user["role"]}},
                    headers={"Set-Cookie": f"sid={token}; Path=/; HttpOnly; SameSite=Lax"},
                )
                return

            if path == "/api/auth/logout":
                token = self._parse_cookies().get("sid")
                if token:
                    cur.execute("DELETE FROM sessions WHERE token = ?", (token,))
                    conn.commit()
                self._json_response({"ok": True}, headers={"Set-Cookie": "sid=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax"})
                return

            if path == "/api/admin/teachers":
                user = self._require_admin(cur)
                if not user:
                    return
                name = str(body.get("name", "")).strip()
                department = str(body.get("department", "")).strip()
                if len(name) < 2:
                    self._json_response({"error": "老师姓名至少2个字"}, HTTPStatus.BAD_REQUEST)
                    return
                if not department:
                    self._json_response({"error": "请填写所属部门"}, HTTPStatus.BAD_REQUEST)
                    return
                cur.execute("SELECT id FROM teachers WHERE name = ?", (name,))
                if cur.fetchone():
                    self._json_response({"error": "该老师已存在"}, HTTPStatus.BAD_REQUEST)
                    return
                cur.execute("INSERT INTO teachers(name, department) VALUES (?, ?)", (name, department))
                conn.commit()
                self._json_response({"ok": True, "teacher_id": cur.lastrowid}, HTTPStatus.CREATED)
                return

            m = re.fullmatch(r"/api/admin/reviews/(\d+)/flag", path)
            if m:
                user = self._require_admin(cur)
                if not user:
                    return
                review_id = int(m.group(1))
                flagged_raw = body.get("flagged")
                flagged = 1 if bool(flagged_raw) else 0
                cur.execute("SELECT id FROM reviews WHERE id = ?", (review_id,))
                if not cur.fetchone():
                    self._json_response({"error": "Review not found"}, HTTPStatus.NOT_FOUND)
                    return
                cur.execute("UPDATE reviews SET is_suspicious = ? WHERE id = ?", (flagged, review_id))
                conn.commit()
                self._json_response({"ok": True, "is_suspicious": flagged})
                return

            m = re.fullmatch(r"/api/teachers/(\d+)/reviews", path)
            if m:
                user = self._require_login(cur)
                if not user:
                    return
                teacher_id = int(m.group(1))
                review_type = str(body.get("review_type", "mentor")).strip().lower()
                if review_type not in {"course", "mentor"}:
                    self._json_response({"error": "评价类型必须是 course 或 mentor"}, HTTPStatus.BAD_REQUEST)
                    return
                is_course = review_type == "course" or ("teaching_score" not in body and "workload_score" not in body)
                review_type = "course" if is_course else "mentor"

                if "comment" not in body:
                    self._json_response({"error": "Missing field: comment"}, HTTPStatus.BAD_REQUEST)
                    return
                comment = str(body["comment"]).strip()
                if len(comment) < 3:
                    self._json_response({"error": "Comment is too short"}, HTTPStatus.BAD_REQUEST)
                    return

                course_name = ""
                self_grade = None

                if is_course:
                    for key in ["course_name", "self_grade", "overall_score", "difficulty_score"]:
                        if key not in body:
                            self._json_response({"error": f"Missing field: {key}"}, HTTPStatus.BAD_REQUEST)
                            return
                    course_name = str(body.get("course_name", "")).strip()
                    if len(course_name) < 2:
                        self._json_response({"error": "课程评价需要填写课程名称"}, HTTPStatus.BAD_REQUEST)
                        return
                    try:
                        self_grade = float(body["self_grade"])
                    except (ValueError, TypeError):
                        self._json_response({"error": "自己均分必须是数字"}, HTTPStatus.BAD_REQUEST)
                        return
                    if self_grade < 0 or self_grade > 100:
                        self._json_response({"error": "自己均分范围应为 0-100"}, HTTPStatus.BAD_REQUEST)
                        return
                    try:
                        overall = int(body["overall_score"])
                        difficulty = int(body["difficulty_score"])
                    except (ValueError, TypeError):
                        self._json_response({"error": "评分必须是整数"}, HTTPStatus.BAD_REQUEST)
                        return
                    if any(score < 1 or score > 5 for score in [overall, difficulty]):
                        self._json_response({"error": "评分必须在 1-5 之间"}, HTTPStatus.BAD_REQUEST)
                        return
                    teaching = overall
                    workload = overall
                else:
                    required = ["overall_score", "teaching_score", "workload_score", "difficulty_score"]
                    for key in required:
                        if key not in body:
                            self._json_response({"error": f"Missing field: {key}"}, HTTPStatus.BAD_REQUEST)
                            return
                    try:
                        overall = int(body["overall_score"])
                        teaching = int(body["teaching_score"])
                        workload = int(body["workload_score"])
                        difficulty = int(body["difficulty_score"])
                    except (ValueError, TypeError):
                        self._json_response({"error": "Scores must be integers"}, HTTPStatus.BAD_REQUEST)
                        return
                    if any(score < 1 or score > 5 for score in [overall, teaching, workload, difficulty]):
                        self._json_response({"error": "Scores must be in 1-5"}, HTTPStatus.BAD_REQUEST)
                        return

                nickname = str(body.get("nickname", "")).strip() or user["username"]

                cur.execute("SELECT id FROM teachers WHERE id = ?", (teacher_id,))
                if not cur.fetchone():
                    self._json_response({"error": "Teacher not found"}, HTTPStatus.NOT_FOUND)
                    return

                cur.execute(
                    """
                    INSERT INTO reviews(
                        teacher_id, review_type, course_name, self_grade, overall_score, teaching_score, workload_score, difficulty_score, comment, nickname
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (teacher_id, review_type, course_name, self_grade, overall, teaching, workload, difficulty, comment, nickname),
                )
                conn.commit()
                self._json_response({"ok": True, "review_id": cur.lastrowid}, HTTPStatus.CREATED)
                return

            m = re.fullmatch(r"/api/reviews/(\d+)/feedback", path)
            if m:
                user = self._require_login(cur)
                if not user:
                    return
                review_id = int(m.group(1))
                for key in ["score", "message"]:
                    if key not in body:
                        self._json_response({"error": f"Missing field: {key}"}, HTTPStatus.BAD_REQUEST)
                        return

                try:
                    score = int(body["score"])
                except (ValueError, TypeError):
                    self._json_response({"error": "Score must be integer"}, HTTPStatus.BAD_REQUEST)
                    return

                if score < 1 or score > 5:
                    self._json_response({"error": "Score must be in 1-5"}, HTTPStatus.BAD_REQUEST)
                    return

                message = str(body["message"]).strip()
                if len(message) < 2:
                    self._json_response({"error": "Message is too short"}, HTTPStatus.BAD_REQUEST)
                    return

                nickname = str(body.get("nickname", "")).strip() or user["username"]

                cur.execute("SELECT id FROM reviews WHERE id = ?", (review_id,))
                if not cur.fetchone():
                    self._json_response({"error": "Review not found"}, HTTPStatus.NOT_FOUND)
                    return

                cur.execute(
                    """
                    INSERT INTO review_feedback(review_id, score, message, nickname)
                    VALUES (?, ?, ?, ?)
                    """,
                    (review_id, score, message, nickname),
                )
                conn.commit()
                self._json_response({"ok": True, "feedback_id": cur.lastrowid}, HTTPStatus.CREATED)
                return

            self._json_response({"error": "Not found"}, HTTPStatus.NOT_FOUND)
        finally:
            conn.close()

    def handle_api_delete(self, path):
        conn = get_conn()
        cur = conn.cursor()
        try:
            m = re.fullmatch(r"/api/admin/teachers/(\d+)", path)
            if m:
                user = self._require_admin(cur)
                if not user:
                    return
                teacher_id = int(m.group(1))
                cur.execute("SELECT id, name FROM teachers WHERE id = ?", (teacher_id,))
                teacher = cur.fetchone()
                if not teacher:
                    self._json_response({"error": "Teacher not found"}, HTTPStatus.NOT_FOUND)
                    return
                cur.execute("DELETE FROM teachers WHERE id = ?", (teacher_id,))
                conn.commit()
                self._json_response({"ok": True, "teacher_name": teacher["name"]})
                return

            m = re.fullmatch(r"/api/admin/reviews/(\d+)", path)
            if m:
                user = self._require_admin(cur)
                if not user:
                    return
                review_id = int(m.group(1))
                cur.execute("SELECT id FROM reviews WHERE id = ?", (review_id,))
                if not cur.fetchone():
                    self._json_response({"error": "Review not found"}, HTTPStatus.NOT_FOUND)
                    return
                cur.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
                conn.commit()
                self._json_response({"ok": True})
                return
            self._json_response({"error": "Not found"}, HTTPStatus.NOT_FOUND)
        finally:
            conn.close()


def extract_keywords(comments):
    stop_words = {
        "老师",
        "课程",
        "这个",
        "那个",
        "我们",
        "他们",
        "就是",
        "感觉",
        "比较",
        "非常",
        "有点",
        "以及",
        "还有",
        "可以",
        "如果",
        "但是",
        "因为",
        "所以",
        "学习",
        "同学",
        "匿名",
        "用户",
    }
    text = " ".join(comments)
    tokens = re.findall(r"[A-Za-z]{2,}|[\u4e00-\u9fff]{2,}", text)
    clean_tokens = [tok.lower() for tok in tokens if tok not in stop_words]
    counter = Counter(clean_tokens)
    return [{"word": w, "count": c} for w, c in counter.most_common(10)]


def run(host=None, port=None):
    if host is None:
        host = os.getenv("HOST", "0.0.0.0")
    if port is None:
        port = int(os.getenv("PORT", "8000"))
    init_db()
    server = ThreadingHTTPServer((host, port), AppHandler)
    print(f"Server running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run()



