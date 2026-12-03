# -*- coding: utf-8 -*-
"""命令行下载（无界面）：使用已保存的 Cookie 和任务库，下载全部待下载项。

用法：
    .venv/bin/python download_cli.py            # 下载
    .venv/bin/python download_cli.py --retry    # 先把失败项放回队列再下载
与图形界面共用同一个任务库，可随时 Ctrl+C 中断，下次运行断点续传。
"""
from __future__ import annotations

import signal
import sys
import time

import core


def main() -> None:
    cfg = core.load_config()
    core.save_config(cfg)
    cookies = core.load_cookie_dict("photo.baidu.com")
    if not core.cookie_is_logged_in("yike"):
        sys.exit("未登录：请先在界面里粘贴 Cookie")
    db = core.Database()
    if "--retry" in sys.argv:
        print(f"失败项放回队列：{db.retry_failed()}", flush=True)

    def log(msg: str) -> None:
        core.append_log(msg)
        if not msg.startswith(("[下载]", "[时间]")):
            print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

    engine = core.DownloadEngine(cookies, db, cfg, log_cb=log, source="yike")
    signal.signal(signal.SIGTERM, lambda *_: engine.stop())
    print(f"保存到：{cfg['download_dir']}，并发 {cfg.get('concurrency')}", flush=True)
    core.keep_system_awake(True)
    engine.start()
    last_w, last_t = 0, time.time()
    try:
        while any(t.is_alive() for t in engine._threads):
            time.sleep(30)
            s = db.stats()
            now = time.time()
            w = engine.stats.written
            speed = (w - last_w) / max(1e-6, now - last_t)
            last_w, last_t = w, now
            print(f"[进度] 完成 {s['done']}/{s['total']}  失败 {s['failed']}  "
                  f"{core.human_size(s['done_size'])}/{core.human_size(s['total_size'])}  "
                  f"速度 {core.human_size(int(speed))}/s", flush=True)
    except KeyboardInterrupt:
        engine.stop()
    engine.wait(timeout=60)
    core.keep_system_awake(False)
    core.flush_log_buffer()
    s = db.stats()
    print(f"结束：完成 {s['done']}，失败 {s['failed']}，待下载 {s['pending']}", flush=True)
    for it in db.failed_items(20):
        print(f"  失败 {it['name']}：{it['error']}", flush=True)
    db.close()


if __name__ == "__main__":
    main()
