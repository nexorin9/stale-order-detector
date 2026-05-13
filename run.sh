#!/bin/bash
# 医嘱老嘱未停检测器 - Unix 运行脚本

echo "================================================"
echo "医嘱老嘱未停检测器"
echo "================================================"
echo ""

# 检查 Python 是否安装
if ! command -v python &> /dev/null; then
    echo "错误: 未找到 Python，请先安装 Python"
    exit 1
fi

INPUT_FILE=${1:-""}

if [ -z "$INPUT_FILE" ]; then
    echo "用法: ./run.sh [数据文件]"
    echo ""
    echo "示例:"
    echo "  ./run.sh sample_data/orders_sample.csv"
    echo "  ./run.sh sample_data/mock_orders.csv"
    echo ""
    read -p "请输入数据文件路径: " INPUT_FILE
fi

if [ -z "$INPUT_FILE" ]; then
    echo "错误: 未指定数据文件"
    exit 1
fi

echo "正在分析: $INPUT_FILE"
echo ""

# 执行分析
python -m src.cli analyze "$INPUT_FILE" --output-dir output --format csv html

echo ""
echo "分析完成！"
echo "输出目录: output/"
echo ""