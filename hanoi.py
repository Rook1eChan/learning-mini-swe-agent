#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汉诺塔 (Tower of Hanoi) 程序

游戏规则:
1. 有三根柱子（通常称为 A、B、C）
2. 开始时所有盘子按大小顺序放在 A 柱上，最大的在底部
3. 每次只能移动一个盘子
4. 大盘子不能放在小盘子上面

目标: 将所有盘子从 A 柱移动到 C 柱
"""

import sys


def hanoi(n, source='A', target='C', auxiliary='B'):
    """
    递归求解汉诺塔问题
    
    参数:
        n: 盘子数量
        source: 源柱子名称
        target: 目标柱子名称
        auxiliary: 辅助柱子名称
    
    返回:
        移动步骤列表
    """
    steps = []
    
    if n == 1:
        # 基本情况：只有一个盘子，直接移动
        steps.append(f"将盘子从 {source} -> {target}")
    else:
        # 1. 将上面 n-1 个盘子从源柱子移到辅助柱子
        steps.extend(hanoi(n - 1, source, auxiliary, target))
        # 2. 将第 n 个盘子从源柱子移到目标柱子
        steps.append(f"将盘子从 {source} -> {target}")
        # 3. 将 n-1 个盘子从辅助柱子移到目标柱子
        steps.extend(hanoi(n - 1, auxiliary, target, source))
    
    return steps


def visualize_hanoi(n):
    """
    可视化显示汉诺塔状态
    """
    towers = [[] for _ in range(3)]
    
    # 初始化: 所有盘子在第一个塔上 (编号从上到下递减)
    for i in range(n, 0, -1):
        towers[0].append(i)
    
    max_width = n * 2 + 1
    
    def print_towers():
        print("=" * 60)
        print(f"汉诺塔 - {n} 个盘子")
        print("=" * 60)
        
        # 从上到下打印每一层
        for level in range(n, -1, -1):
            row = ""
            for tower_idx, tower in enumerate(towers):
                if level < len(tower):
                    disk_size = tower[level]
                    disk_str = f"{disk_size}"
                    padding = " " * ((max_width - len(disk_str)) // 2)
                    row += f"| {padding}{disk_str}{padding} |  "
                else:
                    row += "|               |  "
            
            print(row)
        
        # 打印塔基线
        print("-" * max_width + "---", end="")
        print("-" * max_width + "---", end="")
        print("-" * max_width + "---")
        
        # 打印柱子标签
        print("   A              B              C")
        print()


def hanoi_interactive(n):
    """
    交互式展示汉诺塔的移动过程
    """
    towers = [[] for _ in range(3)]
    
    # 初始化: 所有盘子在第一个塔上
    for i in range(n, 0, -1):
        towers[0].append(i)
    
    def get_disk_name(size):
        if size <= 9:
            return str(size)
        elif size <= 35:
            return chr(ord('a') + size - 10)
        return str(size)
    
    def print_towers_verbose():
        print("=" * 70)
        print(f"汉诺塔 - {n} 个盘子 (总共 2^{n} - 1 = {2**n - 1} 步)")
        print("=" * 70)
        
        tower_names = ['A', 'B', 'C']
        
        for level in range(n, -1, -1):
            row = ""
            for tower_idx, tower in enumerate(towers):
                tower_name = tower_names[tower_idx]
                if level < len(tower):
                    disk_size = tower[level]
                    disk_str = get_disk_name(disk_size)
                    width = 13
                    padding = " " * ((width - len(disk_str)) // 2)
                    row += f"[{tower_name}] {'*' * disk_size} ({disk_size})\n"
                    row += f"      {padding}{disk_str}{padding}\n"
                    row += f"       {'-' * width}\n"
                else:
                    row += f"[{tower_name}]                   \n"
                    row += f"                       \n"
                    row += f"       ---------------\n"
            
            # 只在第一行打印塔标题
            if level == n:
                print(row)
        
        print()

    steps = hanoi(n)
    
    print_towers_verbose()
    
    move_counts = [0, 0, 0]  # 每个塔的盘子数
    
    step_num = 0
    for step in steps:
        step_num += 1
        
        # 解析移动步骤
        parts = step.split(" ")
        from_tower = parts[3]
        to_tower = parts[-1]
        
        from_idx = ord(from_tower) - ord('A')
        to_idx = ord(to_tower) - ord('A')
        
        # 执行移动
        disk = towers[from_idx].pop()
        towers[to_idx].append(disk)
        
        print(f"\n[{step_num}/{len(steps)}] {step}")
        
        if step_num % 10 == 0 or step_num == len(steps):
            print_towers_verbose()
            input("\n按回车键继续...")
        elif step_num < len(steps):
            input("\n按回车键查看下一步...")
    
    print("\n🎉 恭喜！汉诺塔问题解决！")
    print("=" * 70)


def solve_and_display(n):
    """
    求解并显示汉诺塔的所有步骤
    """
    if n <= 0:
        print("盘子数量必须是正整数")
        return
    
    if n > 20:
        print(f"警告: {n} 个盘子需要移动 2^{n}-1 = {2**n-1} 次")
        print("对于大型盘子数量，建议减少到 <= 10 以获得清晰的输出")
        confirm = input("是否继续? (y/n): ")
        if confirm.lower() != 'y':
            return
    
    steps = hanoi(n)
    
    print("=" * 60)
    print(f"汉诺塔求解 - {n} 个盘子")
    print(f"总共需要移动 {len(steps)} 次")
    print("=" * 60)
    print()
    
    for i, step in enumerate(steps, 1):
        print(f"[{i:>4}] {step}")
    
    print()
    print(f"✅ 完成! 共 {len(steps)} 步")


def main():
    print("\n" + "=" * 60)
    print("   欢迎使用汉诺塔 (Tower of Hanoi) 程序")
    print("=" * 60)
    
    print("\n请选择模式:")
    print("1. 简单模式 - 显示所有移动步骤")
    print("2. 交互模式 - 一步步演示并可选择暂停")
    print("3. 测试模式 - 验证不同盘子数量的解")
    print("4. 退出")
    
    choice = input("\n请输入选择 (1/2/3/4): ").strip()
    
    if choice == '1':
        try:
            n = int(input("请输入盘子数量 (1-15推荐): ").strip())
            solve_and_display(n)
        except ValueError:
            print("请输入有效的数字!")
    
    elif choice == '2':
        try:
            n = int(input("请输入盘子数量 (1-10推荐): ").strip())
            hanoi_interactive(n)
        except ValueError:
            print("请输入有效的数字!")
    
    elif choice == '3':
        print("\n测试不同盘子数量的解:")
        print("-" * 40)
        print(f"{'盘子数':>8} | {'所需步数':>10}")
        print("-" * 40)
        for n in range(1, 11):
            steps = hanoi(n)
            expected = 2**n - 1
            status = "✓" if len(steps) == expected else "✗"
            print(f"{n:>8} | {len(steps):>10} {status}")
        print("-" * 40)
    
    else:
        print("感谢使用，再见！")


if __name__ == "__main__":
    main()
