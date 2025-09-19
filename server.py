import os
import io
import json
import uimodules
import asyncio
import base64
import tornado
from sklearn.datasets import load_breast_cancer
import matplotlib.pyplot as plt
from tornado import websocket
import jupyter_client
from kernel import createKernel, runCode, killKernel
import pandas as pd
from IPython.display import HTML, display, Image


data = load_breast_cancer()
entries = [
    {
        "id": "1",
        "title": "Hello World",
        "content" : "Lorem, ipsum dolor sit amet consectetur adipisicing elit. Voluptatem a culpa fugit, quam vero inventore id repudiandae explicabo magni est, et fugiat veniam aliquid temporibus aspernatur sunt maxime nostrum vel!"
    },
    {
        "id": "2",
        "title": "What's Popping",
        "content": "Lorem, ipsum dolor sit amet consectetur adipisicing elit. Voluptatem a culpa fugit, quam vero inventore id repudiandae explicabo magni est, et fugiat veniam aliquid temporibus aspernatur sunt maxime nostrum vel!"
    }
]
num_data = [1,2,3,4,3,2,1]
# # fig = plt.plot(num_data)

createKernel()

class BaseHandler(tornado.web.RequestHandler):
    def get_current_user(self):
        return self.get_signed_cookie('user')

class MainHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        name = tornado.escape.xhtml_escape(self.current_user)
        self.render('home.html', name = name, entries = entries)

class FileUploadHandler(BaseHandler):
    def post(self):
        files = self.request.files['file']
    
        for file in files:
            body = file['body']

            mem_file = io.BytesIO(body)
            # data = mem_file.read()
            
            df = pd.read_csv(mem_file)
            table_html = df.to_html()
            self.write({
                "table": table_html
            })


    # def prepare(self):
    #     if self.request.headers.get("Content-Type", "").startswith("application/json"):
    #         self.json_args = json.loads(self.request.body)
    #     else:
    #         self.json_args = None


class EditorHandler(BaseHandler):
    def get(self):
        self.render('editor.html')

class PlotHandler(BaseHandler):
    def get(self):
        plt.plot([1, 2, 3, 4], [10, 20, 25, 30], label='Example Line')
        plt.bar(['A','B','C','D'], [10,30,25,50])
        plt.xlabel('X-axis Label')
        plt.ylabel('Y-axis Label')
        plt.title('Simple Plot')
        plt.legend()

        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        plot_url = base64.b64encode(buf.getvalue()).decode()
        buf.close()
        plt.close()

        render_str = f'<img src="data:image/png;base64,{ plot_url }">'

        # display(Image(data=buf.getvalue()))

        return self.render('editor.html', plot_url=plot_url)



class CodeRunner(BaseHandler):
    def post(self):
        code = self.get_body_argument('code')
        print(code)

class AuthHandler(BaseHandler):
    def get(self):
        items = ['Milk', 'Egg', 'Fish']
        self.render('auth.html', title = 'Authentication', items = items, user = self.current_user)

    def post(self):
        self.set_signed_cookie("user", self.get_argument("name"))
        self.redirect('/')
        # self.write("You Wrote "+ self.get_body_argument('message'))

class EntryHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self, entry_id):
        self.render("entry.html", entry = entries[int(entry_id) - 1])

class EchoWebSocket(websocket.WebSocketHandler):
    def open(self):
        print("WebSocket opened")

    def on_message(self, message):
        res = runCode(message)
        self.write_message(f"Result : {res}")

    def on_close(self):
        print("WebSocket closed")
    
    def check_origin(self, origin):
        return True

settings = {
    "template_path" : 'views', 
    "ui_modules" : uimodules,
    "cookie_secret": 'Trabaye',
    "login_url": '/auth',
    # "xsrf_cookies": True,
    "static_path": os.path.join(os.path.dirname(__file__), 'plots'),
    "debug" : True,
    # "autoreload": True

}



def make_app():
    return tornado.web.Application([
        (r"/", MainHandler),
        (r'/auth', AuthHandler),
        # (r'/social', tornado.web.RedirectHandler, dict(url='http://faceboobeskdfhhosdif.com')),
        (r'/entry/([0-9]+)', EntryHandler),
        (r'/editor', EditorHandler),
        (r'/runner', CodeRunner),
        (r'/socket', EchoWebSocket),
        (r"/(apple-touch-icon\.png)", tornado.web.StaticFileHandler,
dict(path=settings['static_path'])),
        (r'/upload', FileUploadHandler),
        (r'/plot', PlotHandler)

    ], **settings)

async def main():
    app = make_app()
    app.listen(2001)
    tornado.ioloop.IOLoop.current().start()
    # await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
    # main()