#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据清理和导入脚本
删除所有现有数据，并导入新的知识点数据
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.repositories.knowledge_repository import KnowledgeRepository
from backend.entities.knowledge_entity import KnowledgePoint


def clear_all_data():
    """删除所有现有数据"""
    print("🗑️  开始清理现有数据...")

    repo = KnowledgeRepository()

    try:
        with repo.get_connection() as conn:
            cursor = conn.cursor()

            # 清空知识点表（级联删除相关例题）
            cursor.execute("DELETE FROM knowledge_points")
            cursor.execute("ALTER TABLE knowledge_points AUTO_INCREMENT = 1")
            cursor.execute("DELETE FROM example_questions")
            cursor.execute("ALTER TABLE example_questions AUTO_INCREMENT = 1")

            conn.commit()
            print("✅ 所有数据已清理")

    except Exception as e:
        print(f"❌ 清理数据时出错: {e}")
        return False

    return True


def import_new_data():
    """导入新的知识点数据"""
    print("📥 开始导入新数据...")

    # 从表格中提取的数据，包含数学公式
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
1. 求根公式：$x = \frac{b}{a}$ （$ax + b = 0$ 的解）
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
            'specific_points': '''1. 路程与坐标互化：$P$ 点坐标 $x = \text{起点} \pm \text{速度} \times t$
2. 追及与相遇：利用相对速度或距离差列方程
3. 中点公式的应用：若 $M$ 是 $AB$ 中点，则 $x_M = \frac{x_A + x_B}{2}$，这是解决复杂动点问题的神器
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
- 中点坐标：$x_M = \frac{x_A + x_B}{2}$''',
            'frequency': '极高'
        },
        {
            'grade': 7,
            'semester': '上册',
            'module': '数轴与动态几何',
            'core_point': '线段动点问题（几何图形版）',
            'specific_points': '''1. 双中点模型：$M$ 是 $AC$ 中点，$N$ 是 $BC$ 中点，不管 $C$ 点怎么动，$MN = \frac{1}{2}AB$（长度定值）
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
            'specific_points': '''1. 旋转角速度：类似于追及问题，$\text{角度} = \text{速度} \times t$
2. 角平分线夹角模型：若 $OC$ 平分 $\angle AOB$，射线 $OD$ 在内部转动，$OD$ 平分 $\angle AOC$，寻找这类角之间的倍数关系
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

    repo = KnowledgeRepository()

    try:
        for i, data in enumerate(new_data, 1):
            knowledge_point = KnowledgePoint(
                grade=data['grade'],
                semester=data['semester'],
                module=data['module'],
                core_point=data['core_point'],
                specific_points=data['specific_points'],
                key_methods=data['key_methods'],
                frequency=data['frequency']
            )

            knowledge_id = repo.add_knowledge_point(knowledge_point)
            print(f"✅ 导入第 {i} 条: {data['module']} - {data['core_point']}")

        print(f"✅ 成功导入 {len(new_data)} 条新数据")
        return True

    except Exception as e:
        print(f"❌ 导入数据时出错: {e}")
        return False


def main():
    """主函数"""
    print("="*60)
    print("📚 数学知识点数据管理系统")
    print("="*60)

    # 清理现有数据
    if not clear_all_data():
        print("❌ 数据清理失败，终止导入")
        return

    print()

    # 导入新数据
    if import_new_data():
        print("\n🎉 数据导入完成！")
        print("📊 导入统计：")
        print("   - 删除所有原有数据")
        print("   - 导入9个核心知识点")
        print("   - 涵盖3个主要模块")
        print("\n🔍 数据结构：")
        print("   - 七年级上册数学")
        print("   - 代数思维篇：数与式的深度运算")
        print("   - 建模思维篇：方程与应用")
        print("   - 数形结合篇：数轴与动态几何")
    else:
        print("❌ 数据导入失败")


if __name__ == "__main__":
    main()