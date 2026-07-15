"""
3层汉诺塔 (Tower of Hanoi) 示例

汉诺塔规则：
1. 每次只能移动一个盘子
2. 大盘子不能放在小盘子上面
3. 可以使用三个柱子（A、B、C）来完成移动

目标：将n个盘子从起始柱(A)通过辅助柱(B)移动到目标柱(C)
"""

def hanoi(n, source='A', target='C', auxiliary='B'):
    """
    递归解决汉诺塔问题
    
    参数:
        n: 盘子数量
        source: 起始柱子名称
        target: 目标柱子名称
        auxiliary: 辅助柱子名称
    
    返回:
        移动步骤列表
    """
    moves = []
    
    if n == 1:
        # 基本情况：只有一个盘子时，直接从源移动到目标
        moves.append(f"盘子1: {source} -> {target}")
    else:
        # 将上面n-1个盘子从源移动到辅助柱
        moves.extend(hanoi(n - 1, source, auxiliary, target))
        # 将最大的盘子从源移动到目标
        moves.append(f"盘子{n}: {source} -> {target}")
        # 将n-1个盘子从辅助柱移动到目标柱
        moves.extend(hanoi(n - 1, auxiliary, target, source))
    
    return moves


def visualize_tower(towers, max_width):
    """
    可视化汉诺塔的状态
    
    参数:
        towers: 字典，包含三个柱子的盘子状态
        max_width: 最大宽度（用于对齐显示）
    """
    print("\n" + "=" * (max_width + 10))
    
    for i in range(max_width, 0, -1):
        row = ""
        for col_name, tower in [("A", towers['A']), ("B", towers['B']), ("C", towers['C'])]:
            disk = tower[-i] if len(tower) >= i else None
            if disk is not None:
                width = disk * 3 + 2
                bar = "█" * width
                row += f"│{bar:^{max_width}}│"
            else:
                row += f"│{'':^{max_width}}│"
        print(row)
    
    # 底部标签
    label_row = "+" + "-" * (max_width + 2) + "+" + "-" * (max_width + 2) + "+" + "-" * (max_width + 2) + "+"
    print(label_row)
    print(f"|{' A ':^{max_width}}|{' B ':^{max_width}}|{' C ':^{max_width}}|")
    print("=" * (max_width + 10))


def hanoi_visual(n, source='A', target='C', auxiliary='B'):
    """
    带可视化的汉诺塔演示
    """
    # 初始化柱子：所有盘子在起始柱上
    towers = {
        'A': list(range(n, 0, -1)),  # 从大到小
        'B': [],
        'C': []
    }
    
    max_width = n * 4 + 4  # 最大盘子的显示宽度
    
    print("\n" + "🎯 3层汉诺塔可视化演示 🎯")
    print(f"目标：将所有 {n} 个盘子从柱 {source} 移动到柱 {target}\n")
    
    # 显示初始状态
    print("初始状态:")
    visualize_tower(towers, max_width)
    
    # 执行移动并显示每步后的状态
    moves = hanoi(n, source, target, auxiliary)
    move_history = []
    
    for step_idx, move in enumerate(moves, 1):
        # 解析移动信息
        parts = move.split(': ')
        disk = int(parts[0].replace('盘子', '').strip())
        from_to = parts[1].split(' -> ')
        from_col, to_col = from_to[0], from_to[1]
        
        # 执行移动
        towers[from_col].remove(disk)
        towers[to_col].append(disk)
        
        # 显示此步
        print(f"\n【步骤 {step_idx}/{len(moves)}】{move}")
        visualize_tower(towers, max_width)
    
    # 最终统计
    print(f"\n✨ 完成！总共使用了 {len(moves)} 步")
    print(f"理论最少步数: 2^{n} - 1 = {2**n - 1} 步")


if __name__ == "__main__":
    # 演示3层汉诺塔
    NUM_DISKS = 3
    
    print("=" * 50)
    print("      汉诺塔 (Tower of Hanoi) - Python 示例")
    print("=" * 50)
    
    # 方式1：简单的递归求解并打印步骤
    print("\n📋 简单模式 - 打印移动步骤:")
    print("-" * 40)
    moves = hanoi(NUM_DISKS)
    for i, move in enumerate(moves, 1):
        print(f"  步骤 {i}: {move}")
    print(f"\n  总步数: {len(moves)}")
    
    # 方式2：带可视化的完整演示
    hanoi_visual(NUM_DISKS)
    
    print("\n\n✅ 汉诺塔演示结束！")
