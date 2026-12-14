# musicdl 桌面面板

一个只依赖 Python 标准库的本地面板，用来查看本机 musicdl 版本、
浏览本地曲库并播放已有音频文件。

## 启动

在仓库根目录运行：

```bash
python panel/app.py
```

然后打开 http://127.0.0.1:8765 。

默认曲库文件夹是当前目录下的 `musicdl_outputs` 和 `downloads`，
也可以指定自己的音乐文件夹：

```bash
python panel/app.py --port 9000 --library /path/to/music
```

## 接口

- `GET /api/status`：musicdl 版本、曲库文件夹和歌曲数量
- `GET /api/library`：本地音频文件列表
- `GET /media/<文件名>`：播放曲库中的音频文件
