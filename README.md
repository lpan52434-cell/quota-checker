# quota-checker

查询免费 AI 额度重置时间的小工具。

## 功能

- 一键查询各免费 AI 服务的剩余额度与重置时间
- 支持 OpenAI / Claude / Gemini / DeepSeek 等（按需扩展）
- 提供倒计时与到期提醒
- 配置保存在本地，凭证不会上传

## 安装

```bash
git clone https://github.com/yourname/quota-checker.git
cd quota-checker
pip install -r requirements.txt
```

## 使用

```bash
cp config.example.yaml config.yaml   # 填入 API Key
python quota.py --all                # 查询全部
python quota.py -p openai            # 指定服务
python quota.py --watch              # 常驻监控
```

输出示例：

```
openai  : 剩余 12 次 / 重置 02:14:30
gemini  : 剩余 45 次 / 重置 14:00:00
```

## 路线图

- [x] 命令行查询
- [ ] 桌面通知
- [ ] Web 面板
- [ ] 适配更多服务

## License

MIT
