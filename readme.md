# 运行说明

### 1. Clone本项目

**Clone**意思是从NJU GitLab或其他版本控制平台下载项目代码到你本地计算机。

- 打开命令行窗口（Windows中是命令提示符，macOS/Linux中是终端）。

- （若已正确安装git）在命令行中输入以下命令来下载项目代码：

  ```bash
  git clone git@git.nju.edu.cn:Windy/diffuser.git
  ```

  或

  ```bash
  git clone https://git.nju.edu.cn/Windy/diffuser.git
  ```

- 下载完成后，进入该项目文件夹：

  ```bash
  cd diffuser
  ```

如果你没有安装`git`，你可以访问项目的GitHub页面，点击“Code”按钮，选择“Download ZIP”，然后将ZIP文件解压到本地。

### 2. 新建一个干净的conda/venv环境

为了避免项目之间的库冲突，通常我们会使用虚拟环境来隔离项目依赖。你可以使用**conda**（Anaconda/Miniconda）或**venv**（Python内置的虚拟环境工具）来创建虚拟环境。以下是两种方法的操作步骤：

#### 使用conda环境（推荐使用Anaconda）

1. **安装Anaconda**（如果没有安装，请先安装Anaconda：[Anaconda官网](https://www.anaconda.com/products/individual)）

2. 在命令行中，输入以下命令来创建一个新的conda虚拟环境（可以给环境取个名字，比如`diffuser`）

   ```bash
   conda create -n diffuser python=3.11.5
   ```

3. 激活虚拟环境：

   ```bash
   conda activate diffuser
   ```

#### 使用venv环境（Python自带工具）

注意使用 Python 3.11.5 以保证没有兼容性问题。

1. 在命令行中，输入以下命令来创建一个新的虚拟环境：

   ```bash
   python -m venv venv
   ```

2. 激活虚拟环境：

   - Windows

     ```bash
     venv\Scripts\activate
     ```
     
   - macOS/Linux

     ```bash
     source venv/bin/activate
     ```

### 3. 安装项目依赖库

虚拟环境创建完成并激活后，我们需要安装项目所依赖的Python库。项目中有一个`requirements.txt`文件，里面列出了所有需要安装的库。

- 在命令行中输入以下命令来安装项目依赖：

  ```bash
  pip install -r requirements.txt
  ```

如果你在安装过程中遇到问题，错误信息可能会显示在命令行中。常见的问题可能是缺少某些依赖库或权限问题。如果是权限问题，尝试使用管理员权限（Windows右键命令提示符选择“以管理员身份运行”）。

### 4. 运行`python rl_test.py`

安装完依赖后，我们可以运行项目中的`rl_test.py`脚本来测试程序。输入以下命令来运行脚本：

```bash
python rl_test.py
```

这时，程序会开始运行并执行里面的代码。运行过程中的输出信息（包括错误信息）会显示在命令行中。

### 5. 收集`app.log`的输出

在程序运行时，会生成一个`app.log`文件，里面记录了程序的日志信息。你需要查看并收集该日志文件，通常用于排查错误。

- `app.log`文件位于项目文件夹中。
- 打开`app.log`文件，查看其中的内容。如果有问题，将其发送给开发人员。

### 问题反馈

如果在运行过程中遇到任何问题，以下是一些常见的反馈方法：

1. **错误信息**：将命令行窗口中的错误信息完整地复制粘贴给开发人员，同时发送日志文件。
2. **操作系统和Python版本**：告诉开发人员你使用的操作系统（Windows/macOS/Linux）和Python的版本。
3. **依赖安装问题**：如果某些库无法安装，检查网络连接，并尝试使用`pip install --upgrade pip`更新`pip`，然后重新运行`pip install -r requirements.txt`。
4. **日志文件**：如果程序运行后生成了`app.log`文件，确保将日志内容一并发送给开发人员。
