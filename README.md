# updateproof


[![ci](https://github.com/xuange-hu/updateproof/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/updateproof/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/updateproof/releases/tag/v1)

**「这个更新是谁发的、签名和上次一致吗？」updateproof 对同一 kit 的 before/after 发布者、签名算法、签名值做逐字段 diff，把静默换签名的更新钉出来。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd updateproof
python -m pip install "updateproof @ git+https://github.com/xuange-hu/updateproof@v1"
python -m updateproof --before config/before.json --after config/after.json
python -m updateproof --before config/before.json --after config/after.json --format json
python -m updateproof --before config/before.json --after config/after.json --fail-on critical
```

第一条命令输出：

```text
updateproof report
  scanned   : 1
  findings  : 4
  [critical] UP001 after.json:2 signer identity changed
             evidence: before=team-a after=attacker
  [critical] UP002 after.json:2 signature downgraded to unsigned
             evidence: before signed, after unsigned
  [high    ] UP003 after.json:2 signature algorithm weakened
             evidence: ed25519 -> md5
  [medium  ] UP004 after.json:2 provenance source changed
             evidence: github.com/org/agent-kit -> github.com/fork/agent-kit
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| UP001 | critical | update is signed by a different identity than the prior release |
| UP002 | critical | prior release was signed but update is unsigned |
| UP003 | high | update uses a weaker signature algorithm |
| UP004 | medium | build source repository changed between releases |

## 设计要点

- This is a two-input reconciliation tool: before.json and after.json must both be readable JSON objects.
- Signer change and signature removal are critical because they break the trust chain outright.
- Algorithm weakening uses a strength ranking (ed25519 > sha256 > sha1 > md5 > none).
- Source change is a medium provenance signal — forks are sometimes legitimate but must be visible.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026-12 Docker Sandboxes 恶意更新 + SLSA provenance 要求。与 sigcover(v7) 的签名覆盖率不同：这里做「同一 kit 两次发布之间」的签名/发布者漂移核验（双文件对账）。

## 许可

MIT — xuange-hu
