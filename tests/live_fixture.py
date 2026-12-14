"""Paced HLS test over loopback TLS. No provider media or production changes."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
import os
import ssl
import subprocess
import time
import quality


class Quiet(SimpleHTTPRequestHandler):
    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (ConnectionResetError, BrokenPipeError):
            pass  # The lightweight check reads only the first 4096 bytes.

    def log_message(self, *_):
        pass


def run():
    with TemporaryDirectory() as directory:
        root = Path(directory)
        cert, key = root/"cert.pem", root/"key.pem"
        media = root/"media"
        media.mkdir()
        subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-days","1",
                        "-subj","/CN=localhost","-addext","subjectAltName=IP:127.0.0.1",
                        "-keyout",str(key),"-out",str(cert)],check=True,stderr=subprocess.PIPE)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cert,key)
        with ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=directory+"/media")) as server:
            server.socket = context.wrap_socket(server.socket,server_side=True)
            Thread(target=server.serve_forever,daemon=True).start()
            proc = subprocess.Popen(["ffmpeg","-nostdin","-loglevel","error","-re","-f","lavfi","-i",
                "testsrc2=size=320x180:rate=15","-f","lavfi","-i","sine=frequency=650","-t","95",
                "-c:v","libx264","-preset","ultrafast","-g","30","-sc_threshold","0","-c:a","aac",
                "-f","hls","-hls_time","2","-hls_list_size","5","-hls_flags","temp_file","live.m3u8"],cwd=media)
            try:
                end = time.monotonic()+20
                while not (media/"live4.ts").exists():
                    if proc.poll() is not None or time.monotonic()>end:
                        raise RuntimeError("fixture did not start")
                    time.sleep(.2)
                with patch.dict(os.environ,SSL_CERT_FILE=str(cert),NO_PROXY="127.0.0.1",no_proxy="127.0.0.1"):
                    url=f"https://127.0.0.1:{server.server_port}/live.m3u8"
                    result=quality.probe(dict(url=url,provider="fixture",channel="synthetic"),True)
                    print(result)
                    if not result["ok"] or result["seconds"]<60 or result["resolution"]!="320x180":
                        raise RuntimeError("synthetic HLS playback failed")
            finally:
                proc.terminate()
                proc.wait(timeout=10)
                server.shutdown()


if __name__=="__main__":
    run()
