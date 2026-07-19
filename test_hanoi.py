#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汉诺塔程序测试脚本
"""

def hanoi(n, source='A', target='C', auxiliary='B'):
    """递归求解汉诺塔问题"""
    steps = []
    
    if n == 1:
        steps.append(f"将盘子从 {source} -> {target}")
    else:
        steps.extend(hanoi(n - 1, source, auxiliary, target))
        steps.append(f"将盘子从 {source} -> {target}")
        steps.extend(hanoi(n - 1, auxiliary, target, source))
    
    return steps


def validate_moves(n):
    """验证移动步骤的有效性"""
    towers = {'A': [], 'B': [], 'C': []}
    
    # 初始化: 所有盘子在 A 柱上 (从上到下编号递减)
    for i in range(n, 0, -1):
        towers['A'].append(i)
    
    steps = hanoi(n)
    
    print(f"\n验证 {n} 个盘子的移动:")
    print("-" * 50)
    
    for step_num, step in enumerate(steps, 1):
        # 解析格式: "将盘子从 X -> Y"
        # split后: ['将盘子从', 'X', '->', 'Y']
        parts = step.split(" ")
        from_tower = parts[1]   # 第二个元素是源柱子
        to_tower = parts[-1]    # 最后一个元素是目标柱子
        
        # 检查源柱子是否非空
        if not towers[from_tower]:
            print(f"[错误] 第 {step_num} 步: 源柱子 {from_tower} 为空!")
            print(f"   步骤: {step}")
            return False
        
        disk = towers[from_tower].pop()
        
        # 检查目标柱子是否可以放置该盘子
        if towers[to_tower] and towers[to_tower][-1] < disk:
            print(f"[错误] 第 {step_num} 步: 大盘子 ({disk}) 放在小盘子上面!")
            return False
        
        towers[to_tower].append(disk)
    
    # 检查所有盘子是否都在 C 柱
    if len(towers['C']) == n and len(towers['A']) == 0 and len(towers['B']) == 0:
        print(f"✅ 验证通过! 共 {len(steps)} 步")
        return True
    else:
        print(f"[错误] 最终状态不正确")
        return False


# 测试不同盘子数量
print("=" * 60)
print("       汉诺塔程序验证测试")
print("=" * 60)

all_passed = True
for n in [1, 2, 3, 4, 5, 6]:
    steps = hanoi(n)
    expected_steps = 2**n - 1
    
    if len(steps) != expected_steps:
        print(f"[失败] {n} 个盘子: 预期 {expected_steps} 步, 实际 {len(steps)} 步")
        all_passed = False
    elif validate_moves(n):
        pass  # validate_moves already printed success
    else:
        all_passed = False

print("\n" + "=" * 60)
if all_passed:
    print("✅ 所有测试通过!")
else:
    print("❌ 部分测试失败")
print("=" * 60)
