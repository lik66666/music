#!/bin/bash

# 音乐播放器部署脚本

# 变量设置
APP_DIR="/opt/music-player"
GIT_REPO="https://github.com/yourusername/music-player.git"  # 替换为你的Git仓库
VENV_DIR="$APP_DIR/venv"
PORT=5000

# 安装依赖
echo "安装系统依赖..."
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git

# 克隆代码仓库
if [ -d "$APP_DIR" ]; then
    echo "更新代码..."
    cd "$APP_DIR"
    git pull origin main
else
    echo "克隆代码仓库..."
    git clone "$GIT_REPO" "$APP_DIR"
    cd "$APP_DIR"
fi

# 创建并激活虚拟环境
echo "配置Python环境..."
python3 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"

# 安装Python依赖
pip install -r "$APP_DIR/backend/requirements.txt"

# 确保音乐目录存在
mkdir -p "$APP_DIR/backend/music"

# 设置系统服务
echo "配置系统服务..."
sudo tee /etc/systemd/system/music-player.service << EOF
[Unit]
Description=Music Player Service
After=network.target

[Service]
User=ubuntu
WorkingDirectory=$APP_DIR/backend
ExecStart=$VENV_DIR/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 启动服务
sudo systemctl daemon-reload
sudo systemctl enable music-player
sudo systemctl restart music-player

echo "部署完成！音乐播放器已启动在端口 $PORT"
