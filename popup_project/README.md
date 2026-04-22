# popup_project

一个简单的 Python 弹窗项目。

## 功能

- 启动后按定时间隔自动弹出多个窗口。
- 弹窗数量由 `config.json` 中的 `popup_count` 控制。
- 弹窗时间间隔由 `config.json` 中的 `popup_interval_seconds` 控制, 单位为秒。
- 是否启用提示音由 `config.json` 中的 `enable_sound` 控制。
- 默认弹窗数量为 `20`。
- 默认间隔为 `0.2` 秒。
- 默认提示音开关为 `true`。

## 运行方式

在 Windows PowerShell 中执行:

```powershell
cd D:\xiong_xiong\many_windows\popup_project
python .\main.py
```

## 配置示例

`config.json`:

```json
{
  "popup_count": 20,
  "popup_interval_seconds": 0.2,
  "enable_sound": true
}
```
