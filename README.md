# quota-checker

查询免费 AI 额度重置时间的小工具。内置规则表，打印各服务额度与下次重置倒计时。

## 功能

- 内置服务：腾讯 TokenHub、flm、Groq、Coarena、DreamPrompting、Plugsky
- Coarena 按 00:00 UTC 重置，自动换算成本机本地时间显示
- DreamPrompting 为滚动 24 小时窗口（50 万 tokens + 5000 次），无固定重置时刻，表格显示「滚动窗口」、JSON 里 `next_reset_local` 为 null
- `--json` 输出，方便脚本/定时任务消费
- 仅 Python 标准库，无需 API Key，不联网、不上传凭证

## 使用

```bash
git clone https://github.com/lpan52434-cell/quota-checker.git
cd quota-checker
python3 quota_checker.py          # 表格输出
python3 quota_checker.py --json   # JSON 输出
python3 quota_checker.py -h       # 帮助
```

输出示例（节选）：

```
服务              额度                      下次重置(本地)      倒计时
----------------------------------------------------------------------
Coarena           pricing=0 免费模型        2027-01-02 08:00    1天 07:38:46
```

## 说明

- 额度与重置规则来自维护者实测记录（见 [free-ai-tools](https://github.com/lpan52434-cell/free-ai-tools)），免费政策随时可能变更，以各平台官方为准。
- 本工具只算重置时间，不查询真实剩余用量（多数免费档无用量查询 API）。

## 路线图

- [x] 命令行查询
- [x] JSON 输出
- [ ] 桌面通知
- [ ] Web 面板
- [ ] 适配更多服务

## License

MIT
