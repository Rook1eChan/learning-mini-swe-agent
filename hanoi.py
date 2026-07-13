"""
汉诺塔 (Tower of Hanoi) 示例程序

汉诺塔是一个经典的递归算法问题。游戏规则如下：
1. 有三根柱子（通常称为A、B、C）
2. 最初所有盘子都在A柱上，从小到大堆叠
3. 每次只能移动一个盘子
4. 大盘子不能放在小盘子上面
5. 目标是将所有盘子从A柱移动到C柱

时间复杂度: O(2^n - 1)，其中n是盘子数量
空间复杂度: O(n)，递归栈的深度
"""


def hanoi(n, source='A', target='C', auxiliary='B'):
    """
    解决汉诺塔问题的递归函数
    
    参数:
        n (int): 盘子数量
        source (str): 源柱子名称，默认为'A'
        target (str): 目标柱子名称，默认为'C'
        auxiliary (str): 辅助柱子名称，默认为'B'
    
    返回:
        list: 移动步骤列表，每个元素是一个元组 (from, to)
    """
    if n == 1:
        return [(source, target)]
    
    steps = []
    # 将前n-1个盘子从source移动到auxiliary，使用target作为辅助
    steps.extend(hanoi(n - 1, source, auxiliary, target))
    # 将第n个盘子从source移动到target
    steps.append((source, target))
    # 将n-1个盘子从auxiliary移动到target，使用source作为辅助
    steps.extend(hanoi(n - 1, auxiliary, target, source))
    
    return steps


def visualize_hanoi(n):
    """
    可视化展示汉诺塔的初始状态和最终状态
    
    参数:
        n (int): 盘子数量
    """
    tower_width = 4 * n + 1
    
    print("\n" + "=" * tower_width)
    print("         汉诺塔状态 (n={})".format(n))
    print("=" * tower_width)
    
    # 打印初始状态（所有盘子在A柱）
    print("[初始状态] 所有盘子在 A 柱")
    for i in range(n, 0, -1):
        disk = "*" * (2 * i - 1)
        padding = (tower_width - len(disk)) // 2
        print("A: " + " " * padding + disk + " " * padding)
    print("   |" + " " * (tower_width - 2) + "|  " + "|" + " " * (tower_width - 2) + "|")
    print("   +-------+      +-------+      +-------+")
    print("     柱子A       柱子B       柱子C")
    
    # 打印最终状态（所有盘子在C柱）
    print("\n[最终状态] 所有盘子移到 C 柱")
    for i in range(n, 0, -1):
        disk = "*" * (2 * i - 1)
        padding = tower_width + 2  # C柱偏移量
        print("C: " + " " * padding + disk)
    print("   " + " " * (tower_width) + "|")
    print("   " + " " * (tower_width - 1) + "+-------+")


def main():
    """主函数，演示汉诺塔解决方案"""
    print("=" * 60)
    print("           汉诺塔 (Tower of Hanoi) 示例")
    print("=" * 60)
    
    # 测试不同的盘子数量
    test_cases = [1, 2, 3, 4, 5]
    
    for n in test_cases:
        print("\n" + "-" * 60)
        print("盘子数量: {}".format(n))
        print("预期步数: {}".format(2**n - 1))
        print("-" * 60)
        
        # 获取移动步骤
        steps = hanoi(n)
        
        # 打印每一步
        print("需要 {} 步完成:".format(len(steps)))
        for i, (from_tower, to_tower) in enumerate(steps, 1):
            print("  步骤 {:3d}: 从 '{}' -> '{}'".format(i, from_tower, to_tower))
        
        print("=" * 60)


def interactive_mode():
    """交互模式，让用户自定义盘子数量"""
    print("\n交互式汉诺塔模式")
    print("请输入要移动的盘子数量 (建议 1-7): ", end="")
    
    try:
        n = int(input())
        if n <= 0:
            print("盘子数量必须大于0！")
            return
        if n > 10:
            print("盘子数量较多 ({})，可能会输出很多步骤...".format(n))
    except ValueError:
        print("请输入一个有效的整数！")
        return
    
    steps = hanoi(n)
    print("\n共需要 {} 步完成:".format(len(steps)))
    
    max_digits = len(str(len(steps)))
    for i, (from_tower, to_tower) in enumerate(steps, 1):
        print("  步骤 {:>{width}}: 从 '{}' -> '{}'".format(i, from_tower, to_tower, width=max_digits))
    
    # 显示可视化
    visualize_hanoi(n)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # 命令行参数模式
        try:
            n = int(sys.argv[1])
            if n <= 0:
                print("盘子数量必须大于0！")
                sys.exit(1)
            
            steps = hanoi(n)
            print("汉诺塔 (n={}): 共 {} 步".format(n, len(steps)))
            max_digits = len(str(len(steps)))
            for i, (from_tower, to_tower) in enumerate(steps, 1):
                print("  步骤 {:>{width}}: '{}' -> '{}'".format(i, from_tower, to_tower, width=max_digits))
        except ValueError:
            print("用法: python hanoi.py <盘子数量>")
            sys.exit(1)
    else:
        # 默认演示模式
        main()
        
        # 询问是否进入交互模式
        response = input("\n是否要试一个自定义的盘子数量？(y/n): ")
        if response.lower() == 'y':
            interactive_mode()
