# 俄罗斯方块 (Python + Pygame)

一个使用 Python 编写的简易俄罗斯方块小游戏，基于 `pygame` 实现。

## 功能特性

- 经典 10x20 俄罗斯方块棋盘
- 7 种方块（I/J/L/O/S/T/Z）
- 分数、等级、消行统计
- 显示下一个方块预览
- 随等级提升自动加速下落
- 支持游戏结束后快速重开

## 运行环境

- Python 3.9+
- 依赖：`pygame`

## 安装与运行

在项目目录执行：

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

## 操作说明

- `Left / Right`：左右移动
- `Up`：旋转
- `Down`：加速下落（软降）
- `Space`：直接落地（硬降）
- `R`：重新开始
- `Esc`：退出游戏

## 项目结构

```text
.
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 说明

此项目为学习与练手用途，欢迎基于它继续扩展（例如：暂停功能、最高分保存、音效与背景音乐等）。
