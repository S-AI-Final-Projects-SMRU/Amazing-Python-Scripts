## Aws Script for testing using moto (a AWS testing framework )

The EC2 test requests 100 instances with the demo AMI `ami-123` in Moto.
It prints the instances from the first reservation in response order.
The report includes the first instance ID when the count is exactly 100.
A different count produces the failure message.

## Installation

First of all install [python]("https://www.python.org/downloads/") on your system.
```bash
pip install moto
pip install boto3
pip install Flask
```

## Results

![](https://i.postimg.cc/Jzx6f02c/image1.png)

![](https://i.postimg.cc/L6RVmRfy/image.png)

![](https://i.postimg.cc/Zq1r2h4x/image.png)

### Made with ❤️ by Shantam Sultania

You can find me at:-
[Linkedin](https://www.linkedin.com/in/shantam-sultania-737084175/) or [Github](https://github.com/shantamsultania) .

Happy coding ❤️ .


