import sqlite3
import sys
import os
from datetime import datetime
from typing import List, Optional
from entities.knowledge_entity import KnowledgePoint, ExampleQuestion
from repositories.base_repository import BaseRepository

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from app_config import Config


class KnowledgeRepository(BaseRepository):
    """知识点数据访问层"""

    def __init__(self):
        super().__init__()
        self.config = Config()
        self._init_tables()
        self._insert_professional_data()
        self._insert_default_data()

    def _init_tables(self):
        """初始化知识点相关表"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 检查表是否存在
            cursor.execute("SHOW TABLES LIKE 'knowledge_points'")
            table_exists = cursor.fetchone()

            if table_exists:
                # 表已存在，检查并添加新列
                cursor.execute("SHOW COLUMNS FROM knowledge_points LIKE 'grade'")
                grade_column = cursor.fetchone()

                if not grade_column:
                    cursor.execute("ALTER TABLE knowledge_points ADD COLUMN grade INT NOT NULL DEFAULT 1")
                    print("✅ 添加 grade 列")

                cursor.execute("SHOW COLUMNS FROM knowledge_points LIKE 'semester'")
                semester_column = cursor.fetchone()

                if not semester_column:
                    cursor.execute("ALTER TABLE knowledge_points ADD COLUMN semester VARCHAR(10) NOT NULL DEFAULT '上册'")
                    print("✅ 添加 semester 列")
            else:
                # 表不存在，创建新表
                cursor.execute('''
                    CREATE TABLE knowledge_points (
                        id INT PRIMARY KEY AUTO_INCREMENT,
                        grade INT NOT NULL DEFAULT 1,
                        semester VARCHAR(10) NOT NULL DEFAULT '上册',
                        module TEXT NOT NULL,
                        core_point TEXT NOT NULL,
                        specific_points TEXT NOT NULL,
                        key_methods TEXT NOT NULL,
                        frequency TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                    )
                ''')
                print("✅ 创建 knowledge_points 表")

            # 创建例题表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS example_questions (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    knowledge_point_id INTEGER,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    explanation TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (knowledge_point_id) REFERENCES knowledge_points (id)
                )
            ''')

            # 创建索引 (MySQL语法)
            try:
                cursor.execute('CREATE INDEX idx_knowledge_grade_semester ON knowledge_points(grade, semester)')
            except Exception as e:
                print(f"索引已存在或创建失败: {e}")

            try:
                cursor.execute('CREATE INDEX idx_knowledge_module ON knowledge_points(module)')
            except Exception as e:
                print(f"索引已存在或创建失败: {e}")

            try:
                cursor.execute('CREATE INDEX idx_example_knowledge_id ON example_questions(knowledge_point_id)')
            except Exception as e:
                print(f"索引已存在或创建失败: {e}")

            conn.commit()

    def _insert_professional_data(self):
        """插入用户提供的专业知识点数据"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 检查是否已有7年级上册的专业数据
            cursor.execute("SELECT COUNT(*) FROM knowledge_points WHERE grade = 7 AND semester = '上册'")
            if cursor.fetchone()[0] > 0:
                print("✅ 7年级上册专业数据已存在，跳过插入")
                return

            # 七年级上册专业知识点数据
            professional_data = [
                # 模块一：数与式的深度运算（代数思维）
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '数与式的深度运算',
                    'core_point': '有理数混合运算技巧',
                    'specific_points': '1. 分数与小数的高精度互换计算\n2. 绝对值零点分段法的系统应用\n3. 乘法公式在复杂计算中的灵活运用\n4. 观察找规律在数列计算中的实践',
                    'key_methods': '拆分-重组法：将复杂算式按运算优先级拆分，重组便于计算的部分。\n整体思想：巧用运算律，将算式整体变形。\n分类讨论：对绝对值和参数问题进行系统分类。',
                    'frequency': '极高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '数与式的深度运算',
                    'core_point': '整式乘除中的代数思维',
                    'specific_points': '1. 幂的运算性质综合应用\n2. 整式乘法公式的几何意义理解\n3. 因式分解在化简求值中的妙用\n4. 配方法在完全平方式中的应用',
                    'key_methods': '公式变形法：熟练运用公式的各种变形形式。\数形结合：理解乘法公式的几何背景。\n构造法：通过构造完全平方式或乘法公式解决问题。',
                    'frequency': '极高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '数与式的深度运算',
                    'core_point': '代数式的化简与求值进阶',
                    'specific_points': '1. 整体代入法在复杂求值中的应用\n2. 换元法解决高次化简问题\n3. 参数取值范围的代数推理\n4. 代数恒等式的证明技巧',
                    'key_methods': '整体代换：将复杂代数式视为整体进行代入计算。\降次思想：通过因式分解降低代数式的次数。\分类讨论：对参数的不同取值情况进行分类分析。',
                    'frequency': '高'
                },

                # 模块二：方程与应用（建模思维）
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '方程与应用',
                    'core_point': '一元一次方程的建模应用',
                    'specific_points': '1. 行程问题的多种建模方法\n2. 工程问题的效率建模思路\n3. 利润问题的成本收益分析\n4. 方案决策的最优化建模',
                    'key_methods': '表格分析法：用表格梳理复杂数量关系。\线段图示法：直观展示行程问题中的等量关系。\成本-收益分析：建立利润问题的数学模型。',
                    'frequency': '极高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '方程与应用',
                    'core_point': '含参方程的解的理论分析',
                    'specific_points': '1. 方程解的存在性与唯一性\n2. 参数取值对方程解的影响\n3. 同解方程的判定条件\n4. 方程整数解的求解策略',
                    'key_methods': '代数推理：通过分析系数关系推断解的性质。\分类讨论：按参数的不同取值范围讨论解的情况。\构造法：构造满足特定条件的方程。',
                    'frequency': '高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '方程与应用',
                    'core_point': '方程组的实际应用建模',
                    'specific_points': '1. 二元一次方程组的几何意义\n2. 多元实际问题的方程组建模\n3. 不定方程的整数解问题\n4. 方程与不等式的综合应用',
                    'key_methods': '消元思想：灵活运用加减消元法和代入消元法。\几何直观：理解方程组的解的几何意义。\数形结合：将方程组问题转化为图形问题。',
                    'frequency': '高'
                },

                # 模块三：数轴与动态几何（数形结合）
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '数轴与动态几何',
                    'core_point': '数轴动点问题的代数建模',
                    'specific_points': '1. 单点运动的坐标表示法\n2. 两点相遇追及问题的方程建模\n3. 多点运动的复杂关系分析\n4. 动点轨迹的函数描述',
                    'key_methods': '坐标法：建立数轴坐标系，用坐标表示点的位置。\方程思想：根据运动的时间关系建立方程。\函数观点：将动点坐标表示为时间的函数。',
                    'frequency': '极高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '数轴与动态几何',
                    'core_point': '绝对值几何意义的深度应用',
                    'specific_points': '1. |x-a|的距离意义及最值问题\n2. 绝对值不等式的几何解法\n3. 多重绝对值的数轴分析\n4. 绝对值在几何证明中的应用',
                    'key_methods': '几何直观：将绝对值理解为数轴上的距离。\零点分析法：确定绝对值的零点进行分类讨论。\数形结合：结合数轴和代数方法综合解题。',
                    'frequency': '极高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '数轴与动态几何',
                    'core_point': '数形结合思想在几何证明中的应用',
                    'specific_points': '1. 线段数量关系的代数表示\n2. 几何图形的坐标化证明\n3. 动态几何中的不变量探求\n4. 几何最值问题的代数求解',
                    'key_methods': '坐标法：建立适当的坐标系表示几何图形。\代数法：用代数运算证明几何性质。\运动观点：用运动的观点分析几何问题。',
                    'frequency': '高'
                }
            ]

            # 插入专业知识点数据
            for data in professional_data:
                cursor.execute('''
                    INSERT INTO knowledge_points
                    (grade, semester, module, core_point, specific_points, key_methods, frequency)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                ''', (
                    data['grade'],
                    data['semester'],
                    data['module'],
                    data['core_point'],
                    data['specific_points'],
                    data['key_methods'],
                    data['frequency']
                ))

            conn.commit()

    def _insert_default_data(self):
        """插入默认的知识点数据"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 检查是否已有数据
            cursor.execute("SELECT COUNT(*) FROM knowledge_points")
            if cursor.fetchone()[0] > 0:
                return  # 已有数据，不重复插入

            # 七年级数学压轴题核心知识点数据 (更新为包含年级和学期)
            knowledge_data = [
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '数与式',
                    'core_point': '绝对值的综合应用',
                    'specific_points': '1. 化简与求值：利用数轴或代数意义化简含字母、多层的绝对值算式。\n2. 几何意义：求|x-a|+|x-b|类式子的最值；理解绝对值作为距离。\n3. 绝对值方程',
                    'key_methods': '零点分段法：根据使各绝对值为零的"零点"将数轴分段讨论。\n几何意义法：将代数问题转化为数轴上的距离问题求解，尤其适用于求最值。',
                    'frequency': '极高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '数与式',
                    'core_point': '数轴上的动点问题',
                    'specific_points': '1. 基础运动：用代数式表示动点坐标，求相遇、追及时间。\n2. 折返与变速运动：运动过程中方向或速度发生改变。\n3. 关系探究：两动点距离是否为定值；与中点、线段倍分关系结合。',
                    'key_methods': '方程思想：依据"路程=速度×时间"及等量关系（如距离和、差）建立方程。\n分类讨论：对点的不同位置（线段上、延长线上）、运动方向进行分段讨论。',
                    'frequency': '极高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '图形与几何',
                    'core_point': '线段上的动点问题',
                    'specific_points': '1. 线段计算：求满足特定条件（如某线段几倍于另一线段）的运动时间。\n2. 关系探究：线段和差（如PA+PB）是否为定值；与中点结合的问题。',
                    'key_methods': '分类讨论：根据动点在线段上、延长线上的不同位置进行讨论。\n数形结合与方程：将几何线段关系转化为含时间的代数方程求解。',
                    'frequency': '高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '图形与几何',
                    'core_point': '角度中的动态问题（动角问题）',
                    'specific_points': '1. 角度计算：射线旋转产生的角度和、差、倍、分关系。\n2. 定值探究：在旋转过程中，某些角的和或差是否为定值。\n3. 存在性问题：是否存在某一时刻，使得射线是角平分线或满足特定角度。\n4. 三角板旋转：与含30°、45°、60°、90°的三角板结合的综合题。',
                    'key_methods': '步骤化解题：①找目标角；②用"起始角±速度×时间"表示角；③列方程。\n分类讨论：旋转方向未定、位置关系不明时，必须全面讨论。\n方程思想：将角度关系转化为关于时间t的方程。',
                    'frequency': '高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '方程与应用',
                    'core_point': '一元一次方程的综合应用',
                    'specific_points': '1. 复杂行程问题：多对象、变速、环形跑道、往返问题。\n2. 方案决策问题：费用对比、最优方案选择。\n3. 含参方程：根据解的情况（如整数解、同解）求参数值。',
                    'key_methods': '画图列表：清晰梳理运动过程或数量关系。\n寻找等量关系：抓住关键词（如"等于"、"比…多"）建立方程。',
                    'frequency': '高'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '思想与方法',
                    'core_point': '新定义问题',
                    'specific_points': '1. 数轴新定义：如"折线距离"、"友好点"等。\n2. 运算新定义：定义新的运算法则，进行运算或解方程。\n3. 几何新定义：如"三分线"、"和谐角"等。',
                    'key_methods': '阅读理解：仔细阅读材料，理解新定义的本质规则和条件。\n模仿迁移：将新定义的条件转化为熟悉的数学语言或模型进行应用。',
                    'frequency': '中等'
                },
                {
                    'grade': 7,
                    'semester': '上册',
                    'module': '思想与方法',
                    'core_point': '规律探究问题',
                    'specific_points': '1. 数字规律：数列、算式中的规律。\n2. 图形规律：点阵、图案变化中的数量规律。\n3. 周期规律',
                    'key_methods': '从特殊到一般：仔细分析前几项（几个图形），寻找项数与数值的关系。\n归纳概括：用含有序号n的代数式（公式）概括出一般规律。',
                    'frequency': '中等'
                }
            ]

            # 插入知识点数据
            for data in knowledge_data:
                cursor.execute('''
                    INSERT INTO knowledge_points
                    (grade, semester, module, core_point, specific_points, key_methods, frequency)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                ''', (
                    data['grade'],
                    data['semester'],
                    data['module'],
                    data['core_point'],
                    data['specific_points'],
                    data['key_methods'],
                    data['frequency']
                ))

            conn.commit()

    def get_all_knowledge_points(self) -> List[KnowledgePoint]:
        """获取所有知识点"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, grade, semester, module, core_point, specific_points, key_methods,
                       frequency, created_at, updated_at
                FROM knowledge_points
                ORDER BY grade, semester, module, id
            ''')

            rows = cursor.fetchall()
            knowledge_points = []

            for row in rows:
                knowledge_points.append(KnowledgePoint(
                    id=row[0],
                    grade=row[1],
                    semester=row[2],
                    module=row[3],
                    core_point=row[4],
                    specific_points=row[5],
                    key_methods=row[6],
                    frequency=row[7],
                    created_at=row[8],
                    updated_at=row[9]
                ))

            return knowledge_points

    def get_knowledge_point_by_id(self, knowledge_id: int) -> Optional[KnowledgePoint]:
        """根据ID获取知识点"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, grade, semester, module, core_point, specific_points, key_methods,
                       frequency, created_at, updated_at
                FROM knowledge_points
                WHERE id = %s
            ''', (knowledge_id,))

            row = cursor.fetchone()
            if row:
                return KnowledgePoint(
                    id=row[0],
                    grade=row[1],
                    semester=row[2],
                    module=row[3],
                    core_point=row[4],
                    specific_points=row[5],
                    key_methods=row[6],
                    frequency=row[7],
                    created_at=row[8],
                    updated_at=row[9]
                )
            return None

    def get_knowledge_points_by_module(self, module: str) -> List[KnowledgePoint]:
        """根据模块获取知识点"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, grade, semester, module, core_point, specific_points, key_methods,
                       frequency, created_at, updated_at
                FROM knowledge_points
                WHERE module = %s
                ORDER BY id
            ''', (module,))

            rows = cursor.fetchall()
            knowledge_points = []

            for row in rows:
                knowledge_points.append(KnowledgePoint(
                    id=row[0],
                    grade=row[1],
                    semester=row[2],
                    module=row[3],
                    core_point=row[4],
                    specific_points=row[5],
                    key_methods=row[6],
                    frequency=row[7],
                    created_at=row[8],
                    updated_at=row[9]
                ))

            return knowledge_points

    def get_knowledge_points_by_grade_semester(self, grade: int, semester: str) -> List[KnowledgePoint]:
        """根据年级和学期获取知识点"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, grade, semester, module, core_point, specific_points, key_methods,
                       frequency, created_at, updated_at
                FROM knowledge_points
                WHERE grade = %s AND semester = %s
                ORDER BY module, id
            ''', (grade, semester))

            rows = cursor.fetchall()
            knowledge_points = []

            for row in rows:
                knowledge_points.append(KnowledgePoint(
                    id=row[0],
                    grade=row[1],
                    semester=row[2],
                    module=row[3],
                    core_point=row[4],
                    specific_points=row[5],
                    key_methods=row[6],
                    frequency=row[7],
                    created_at=row[8],
                    updated_at=row[9]
                ))

            return knowledge_points

    def get_all_modules(self) -> List[str]:
        """获取所有知识模块"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT DISTINCT module FROM knowledge_points ORDER BY module')
            rows = cursor.fetchall()
            return [row[0] for row in rows]

    def get_all_grades(self) -> List[int]:
        """获取所有年级"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT DISTINCT grade FROM knowledge_points ORDER BY grade')
            rows = cursor.fetchall()
            return [row[0] for row in rows]

    def get_modules_by_grade_semester(self, grade: int, semester: str) -> List[str]:
        """根据年级和学期获取知识模块"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT DISTINCT module FROM knowledge_points
                WHERE grade = %s AND semester = %s
                ORDER BY module
            ''', (grade, semester))
            rows = cursor.fetchall()
            return [row[0] for row in rows]

    def add_knowledge_point(self, knowledge_point: KnowledgePoint) -> int:
        """添加知识点"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO knowledge_points
                (grade, semester, module, core_point, specific_points, key_methods, frequency)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            ''', (
                knowledge_point.grade,
                knowledge_point.semester,
                knowledge_point.module,
                knowledge_point.core_point,
                knowledge_point.specific_points,
                knowledge_point.key_methods,
                knowledge_point.frequency
            ))

            knowledge_id = cursor.lastrowid
            conn.commit()
            return knowledge_id

    def update_knowledge_point(self, knowledge_point: KnowledgePoint) -> bool:
        """更新知识点"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE knowledge_points
                SET grade = ?, semester = ?, module = ?, core_point = ?, specific_points = ?,
                    key_methods = ?, frequency = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            ''', (
                knowledge_point.grade,
                knowledge_point.semester,
                knowledge_point.module,
                knowledge_point.core_point,
                knowledge_point.specific_points,
                knowledge_point.key_methods,
                knowledge_point.frequency,
                knowledge_point.id
            ))

            conn.commit()
            return cursor.rowcount > 0

    def clear_all_data(self):
        """清空所有知识点数据"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                # 清空知识点表（级联删除相关例题）
                cursor.execute("DELETE FROM knowledge_points")
                cursor.execute("ALTER TABLE knowledge_points AUTO_INCREMENT = 1")
                cursor.execute("DELETE FROM example_questions")
                cursor.execute("ALTER TABLE example_questions AUTO_INCREMENT = 1")
                conn.commit()
                print("✅ 所有数据已清理")
                return True
            except Exception as e:
                print(f"❌ 清理数据时出错: {e}")
                conn.rollback()
                return False

    def import_new_table_data(self):
        """导入表格中的新数据"""
        new_data = [
            # 第一模块：数与式的深度运算（代数思维篇）
            {
                'grade': 7,
                'semester': '上册',
                'module': '数与式的深度运算',
                'core_point': '绝对值化简与最值',
                'specific_points': '''1. 零点分段法：处理 $|x-a| + |x-b|$ 类型的绝对值化简
2. 几何意义法：将绝对值理解为数轴上的距离，求最值问题
3. 代数意义法：根据绝对值的代数定义进行分类讨论
4. 绝对值不等式：$|ax+b| > c$ 和 $|ax+b| < c$ 的解法
5. 复杂绝对值：多层嵌套绝对值的处理技巧

重点难点：期中期末必考难点，函数思维雏形''',
                'key_methods': '''零点分段法步骤：
1. 找零点：令每个绝对值为0，求出所有零点
2. 分区间：将数轴按零点分成若干区间
3. 定符号：在每个区间内确定绝对值内式子的符号
4. 去绝对值：根据符号去掉绝对值符号
5. 分段求解：在每个区间内分别求解

几何意义法核心：
- $|x-a|$ 表示点x到点a的距离
- $|x-a| + |x-b|$ 最小值 = $|a-b|$
- 数形结合，直观有效''',
                'frequency': '极高'
            },
            {
                'grade': 7,
                'semester': '上册',
                'module': '数与式的深度运算',
                'core_point': '代数式化简求值',
                'specific_points': '''1. 整体代入法：不求单字母的值，而是将 $x^2 + 3x = 5$ 作为一个整体代入
2. 降次策略：利用已知等式将高次项转化为低次项（如已知 $x^2 = x+1$，求 $x^3$ 的值）
3. 主元思想：在多字母式子中，选定一个字母为主元，重新排列观察结构
4. 因式分解的应用：在化简求值中的灵活运用
5. 配方法的妙用：完全平方式在求值中的应用''',
                'key_methods': '''整体代入技巧：
- 识别结构：观察代数式中重复出现的整体
- 替换变形：用新字母表示整体，简化计算
- 逆向思维：从目标倒推需要的整体代入

降次方法：
- 平方差公式：$a^2 - b^2 = (a+b)(a-b)$
- 立方和差：$a^3 ± b^3 = (a±b)(a^2 ∓ ab + b^2)$
- 循环利用：将高次用低次表示，逐步降次''',
                'frequency': '高'
            },
            {
                'grade': 7,
                'semester': '上册',
                'module': '数与式的深度运算',
                'core_point': '整式的加减无关型问题',
                'specific_points': '''1. "无关"的本质：若代数式的值与 $x$ 无关，则合并同类项后，含 $x$ 的项系数必为0
2. 求参数模型：例如 $A - 2B$ 的值与 $y$ 的取值无关，列出方程令 $y$ 的系数为0
3. 恒等式问题：证明两个代数式恒等，即化简后完全相同
4. 含参代数式的化简：含有参数的代数式化简技巧
5. 多元无关问题：与多个变量无关的参数求法''',
                'key_methods': '''无关型解题步骤：
1. 化简：将代数式进行展开、合并同类项
2. 分离：将含变量的项和常数项分开
3. 系数归零：令所有变量项的系数为0，建立方程组
4. 求解：解方程组求出参数值

关键点：所谓"无关"，就是变量的系数为0''',
                'frequency': '中等'
            },
            {
                'grade': 7,
                'semester': '上册',
                'module': '数与式的深度运算',
                'core_point': '整式的规律探索',
                'specific_points': '''1. 数式规律：周期性变化（如循环小数、个位数字循环）、斐波那契数列变形
2. 图形规律：火柴棒问题、地砖铺设问题，核心是找到 $n$ 与 $n-1$ 或 $n$ 与序号的关系（$an+b$ 或 $n^2$ 模型）
3. 运算规律：观察算式的结构（如裂项相消、平方差公式的初级应用）
4. 递推关系：找出相邻项之间的关系，建立递推公式
5. 求和规律：特殊数列求和，如连续奇数和、连续整数和等''',
                'key_methods': '''规律探索方法：
1. 列举法：写出前几项，观察变化规律
2. 差分法：计算相邻项的差，寻找差值规律
3. 归纳法：从特殊到一般，猜测通项公式
4. 验证法：验证猜想是否正确

常见规律类型：
- 一次函数型：$an+b$
- 二次函数型：$an^2+bn+c$
- 指数型：$a·b^n$
- 分段型''',
                'frequency': '高'
            },

            # 第二模块：方程与应用（建模思维篇）
            {
                'grade': 7,
                'semester': '上册',
                'module': '方程与应用',
                'core_point': '一元一次方程特殊解',
                'specific_points': '''1. 整数解问题：求出 $x$ 的表达式（含参数 $k$），根据 $x$ 是整数，利用整除特性反求 $k$
2. 同解方程：两个方程解相同，或者解互为相反数/倒数，建立新方程求解
3. 错解还原：看错系数、看错符号导致结果错误，倒推原方程系数
4. 无解方程：讨论方程无解的条件（如0·x = 非零数）
5. 无穷解方程：讨论方程有无穷多解的条件（如0·x = 0）''',
                'key_methods': '''特殊解解题策略：
1. 求根公式：$x = \\frac{b}{a}$ （$ax + b = 0$ 的解）
2. 整数解分析：分母约分，考虑整数条件
3. 同解条件：系数对应成比例
4. 反向推理：从错误答案倒推正确系数

关键技巧：
- 参数分离：将参数和未知数分离
- 分类讨论：按参数的不同取值讨论''',
                'frequency': '极高'
            },
            {
                'grade': 7,
                'semester': '上册',
                'module': '方程与应用',
                'core_point': '一元一次方程应用（复杂背景）',
                'specific_points': '''1. 经济利润问题：打折销售、分段计费（水费、电费、出租车费）、方案优化（哪种套餐更划算）
2. 工程与调配：人多活少、配套问题，关键是抓"不变量"（总量不变或比例不变）
3. 不定方程思想：在应用题中列出方程后，利用实际意义（如人数必须是正整数）确定唯一解
4. 行程问题进阶：多次相遇、追及，变速度运动
5. 浓度配比问题：溶液配制、混合问题''',
                'key_methods': '''应用题建模步骤：
1. 审题：理解题意，找出已知和未知
2. 设元：合理设未知数（直接设元或间接设元）
3. 列式：找出等量关系，列出方程
4. 求解：解方程，求出未知数的值
5. 检验：检验是否符合实际意义
6. 作答：写出完整答案

常用等量关系：
- 工程问题：工作总量 = 工作效率 × 工作时间
- 行程问题：路程 = 速度 × 时间
- 利润问题：利润 = 售价 - 成本''',
                'frequency': '极高'
            },

            # 第三模块：数轴与动态几何（数形结合篇）
            {
                'grade': 7,
                'semester': '上册',
                'module': '数轴与动态几何',
                'core_point': '数轴动点问题',
                'specific_points': '''1. 路程与坐标互化：$P$ 点坐标 $x = \\text{起点} \\pm \\text{速度} \\times t$
2. 追及与相遇：利用相对速度或距离差列方程
3. 中点公式的应用：若 $M$ 是 $AB$ 中点，则 $x_M = \\frac{x_A + x_B}{2}$，这是解决复杂动点问题的神器
4. 存在性问题：问"是否存在时刻 $t$ 使得 $PA = 2PB$"，往往需要分类讨论（$P$ 在 $AB$ 左侧、中间、右侧）
5. 多点运动：多个点同时运动，寻找它们之间的位置关系''',
                'key_methods': '''动点问题解题策略：
1. 建立坐标系：将几何问题代数化
2. 表示坐标：用时间t表示动点坐标
3. 距离公式：$|x_2 - x_1|$ 表示两点间距离
4. 分类讨论：根据点的位置关系分类
5. 建立方程：利用距离关系建立关于t的方程
6. 求解检验：求出t并检验是否符合实际

关键公式：
- 动点坐标：$x = x_0 + vt$ 或 $x = x_0 - vt$
- 两点距离：$d = |x_2 - x_1|$
- 中点坐标：$x_M = \\frac{x_A + x_B}{2}$''',
                'frequency': '极高'
            },
            {
                'grade': 7,
                'semester': '上册',
                'module': '数轴与动态几何',
                'core_point': '线段动点问题（几何图形版）',
                'specific_points': '''1. 双中点模型：$M$ 是 $AC$ 中点，$N$ 是 $BC$ 中点，不管 $C$ 点怎么动，$MN = \\frac{1}{2}AB$（长度定值）
2. 折返运动：动点在两点之间往返，需分段计算路程
3. 线段的和差倍分：结合方程思想，设最小线段为 $x$，用 $x$ 表示其他线段列方程
4. 动点路径问题：动点运动形成的轨迹问题
5. 定值问题：在动点过程中寻找不变的量''',
                'key_methods': '''线段动点技巧：
1. 画图分析：画出不同时刻的图形
2. 分段讨论：根据点的位置关系分类
3. 设未知数：通常设最小线段为x
4. 建立方程：利用线段间的数量关系
5. 中点性质：中点坐标公式的灵活应用

特殊模型：
- 三角形中位线：连接三角形两边中点的线段
- 梯形中位线：连接梯形两腰中点的线段
- 定值模型：寻找运动中的不变量''',
                'frequency': '高'
            },
            {
                'grade': 7,
                'semester': '上册',
                'module': '数轴与动态几何',
                'core_point': '动角问题',
                'specific_points': '''1. 旋转角速度：类似于追及问题，$\\text{角度} = \\text{速度} \\times t$
2. 角平分线夹角模型：若 $OC$ 平分 $\\angle AOB$，射线 $OD$ 在内部转动，$OD$ 平分 $\\angle AOC$，寻找这类角之间的倍数关系
3. 不变量：两边同时旋转，两边张开的角度差（或角平分线夹角）可能保持不变
4. 分类讨论：射线在角的内部还是外部？旋转方向是顺时针还是逆时针？必须画出不同图形分别求解
5. 角度计算：结合三角形内角和、外角性质等进行计算''',
                'key_methods': '''动角问题解题步骤：
1. 确定基准：明确初始角度和旋转方向
2. 表示角度：用时间t表示旋转后的角度
3. 寻找关系：找出角之间的等量关系
4. 分类讨论：考虑所有可能的位置情况
5. 建立方程：根据角度关系建立方程
6. 求解验证：求出时间并验证

关键概念：
- 角速度：单位时间内旋转的角度
- 角平分线：将角分成两个相等角的射线
- 方向性：顺时针为负，逆时针为正

注意事项：必须画图，考虑所有情况''',
                'frequency': '高'
            }
        ]

        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                for i, data in enumerate(new_data, 1):
                    cursor.execute('''
                        INSERT INTO knowledge_points
                        (grade, semester, module, core_point, specific_points, key_methods, frequency)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ''', (
                        data['grade'],
                        data['semester'],
                        data['module'],
                        data['core_point'],
                        data['specific_points'],
                        data['key_methods'],
                        data['frequency']
                    ))
                    print(f"✅ 导入第 {i} 条: {data['module']} - {data['core_point']}")

                conn.commit()
                print(f"✅ 成功导入 {len(new_data)} 条新数据")
                return True
            except Exception as e:
                print(f"❌ 导入数据时出错: {e}")
                conn.rollback()
                return False

    def delete_knowledge_point(self, knowledge_id: int) -> bool:
        """删除知识点"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 先删除相关的例题
            cursor.execute("DELETE FROM example_questions WHERE knowledge_point_id = ?", (knowledge_id,))

            # 再删除知识点
            cursor.execute("DELETE FROM knowledge_points WHERE id = %s", (knowledge_id,))

            conn.commit()
            return cursor.rowcount > 0