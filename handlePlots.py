import matplotlib.pyplot as plt
import base64
import os

def encode(file_path):
    with open(file_path, 'rb') as image_file:
        base64_str = base64.b64encode(image_file.read()).decode('utf-8')
        image_file.close()
        os.remove(file_path)
        return base64_str

def get_plots():
    for i , ax in enumerate(plt.gcf().get_axes()):
        image_path = f'plots/plot_{i}.png'
        ax.figure.savefig(image_path)
        res = encode(image_path)
        return f"{ax}<br> <img src='data:image/png;base64,{res}' />"


print(get_plots())
# plt.show()