#!/bin/bash
# 输血科冷链追溯演示脚本
echo "=== 输血科冷链追溯时间线 ==="
echo ""
echo "1. 运行模拟 + 报告"
python src/main.py --mode simulate
echo ""
echo "2. 查询超标血袋"
python src/main.py --mode query --exceed
echo ""
echo "3. 查询指定血袋"
python src/main.py --mode query --bag-id BAG-2024-00001
echo ""
echo "4. 生成报告"
python src/main.py --mode report