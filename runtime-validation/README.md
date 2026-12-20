# 实验数据和脚本

每个用例在 `results/用例名/` 下有两个 CSV 文件。下载仓库后可以在本地打开根目录的 HTML 证据目录。

- 主文件按帧采样。score1、score2、hit2 保留 BCD 数字，hp1、hp2、动作和地址字段按十六进制读，帧号和横坐标按十进制读。
- 以 -writes.csv 结尾的文件记录计分字段写入。一次 BCD 加法可以产生四次字节写入。写入和逐帧读数可能相差一帧。
- 五个结果 JSON 文件含输入、起始条件和结果。无效输入和打空也会保留，具体招式请先查根目录核对表。
- runtime-provenance.json 记录诊断环境。旧固定字库和 SM1 适配导致校验警告，不能据此断言所有模拟器环境完全相同。

## 重跑说明

重跑会覆盖同名日志，建议在独立副本中操作。历史环境为 Windows，模拟器位于本目录下 mame/mame.exe。程序自行准备，游戏与 BIOS 放入 roms/。先按根目录说明生成分析镜像，再在本目录执行以下命令。

```powershell
python build_states.py 00 02 09 0b 0e 14 15 19 1a 1b 1c 1e 1f 20 21 22
python batch_supers.py
python batch_followup.py
python batch_mechanisms.py
python batch_specials.py
python record_extra_examples.py
python build_evidence_report.py
```

启动脚本会模拟按键并设置测试角色。应先检查存档恢复时的角色和双方状态，再解读结果。不同 BIOS、配置和模拟器版本可能改变时序。录像、存档和内存转储仅保留在运行者本地。
