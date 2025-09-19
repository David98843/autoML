import time
from jupyter_client import KernelManager

def createKernel():
    global km
    km = KernelManager(kernel_nam='python3')
    km.start_kernel()

    global kc
    kc = km.client()
    kc.start_channels()

    kc.wait_for_ready()

# def checkPlots():
#     return '''
#     import matplotlib.pyplot as plt
#     import base64
#     import os

#     for i , ax in enumerate(plt.gcf().get_axes()):
#         print(i, ax)
#         image_path = f'plots/plot_{i}.png'
#         ax.figure.savefig(image_path)
#         with open(image_path, 'rb') as image_file:
#             base64_str = base64.b64encode(image_file.read()).decode('utf-8')
#             image_file.close()
#             os.remove(image_path)
#         print(f"{ax.figure}<br> <img src='data:image/png;base64,{res}'>")
#     '''

def runCode(code : str):

    res = ''

    kc.execute(code)
    while True:
        try:
            msg = kc.get_iopub_msg(timeout=5)
            if msg['msg_type'] == 'stream':
                res = msg['content']['text']
            elif msg['msg_type'] == 'execute_result':
                res = msg['content']['data']['text/plain']
            elif msg['msg_type'] == 'error':
                res = ''.join(msg['content']['traceback'])
            if msg['msg_type'] == 'status' and msg['content']['execution_state'] == 'idle':
                break
        except:
            pass

    return res


def killKernel():
    kc.stop_channels()
    km.shutdown_kernel()



# if __name__ == "__main__":
#     createKernel()
#     newCode = '''
#     import matplotlib.pyplot as plt
#     plt.plot([1,2,3,2,1])
#     '''
#     newCode+=checkPlots()
#     import matplotlib.pyplot as plt
#     plt.plot([1,2,3,2,1])
#     # '''+=checkPlots()))
#     # print(runCode(checkPlots()))
# # #     res1 = runCode("name = 'Dave'")
# # #     res2 = runCode("print(name)")
# # #     res3 = runCode("print(1+2+3+4)")
# # #     print(res1, res2, res3)
# # #     killKernel()

