from ntpath import basename
import shutil
from jinja2 import Environment,  select_autoescape, utils
import os
import tomllib
import sys

def arg_or_ask_input(message:str, error: str, arg: int) -> str:
    user_input: str= ""
    required_length = arg + 1
    if len(sys.argv) < required_length:
        user_input = input(message)
    else:
        user_input = sys.argv[arg]

    if len(user_input) == 0:
        raise Exception(error)
    return user_input

def main(): 
    config_filename = arg_or_ask_input("Enter config file: ","config filename is required.",1)
    templates_dir = os.path.join(os.getcwd(),"templates")
    template_file = os.path.join(templates_dir,"systemd_service.j2")
    config_file = os.path.join(os.getcwd(),"config",config_filename)
    config_data = dict()
    config_output = None
    output_path = os.path.join(os.getcwd(),"output")
    systemd_path = "/etc/systemd/system"
    
    if not os.path.exists(config_file):
        raise Exception("config file not found: {}".format(config_file))
    if not os.path.exists(template_file):
        raise Exception("service template file does not exists")
    
    with open(config_file,"r") as f:
        content = f.read()
        if content == "":
            raise Exception("config is empty")
        data = tomllib.loads(content)
        if not "app" in list(data.keys()):
            raise Exception("[app] is missing")
        if not "environment" in list(data.keys()):
            raise Exception("[envinronment] is missing")
        config_data.update(data.get("app",{}))
        config_data.update(data.get("environment",{}))

    with open(template_file,"r") as f:
        template_content = f.read()
        env = Environment(loader=None,autoescape=select_autoescape())
        tpl = env.from_string(template_content)
        config_output = tpl.render(config_data);
    
    if config_output is None:
        raise Exception("config output is empty")

    os.makedirs(output_path,exist_ok=True)
    output_filename = arg_or_ask_input("Enter output filename: ","output filename is required.",2)
    output_file = os.path.join(output_path,output_filename)
    with open(output_file,"w") as f:
        f.write(config_output)
    print("Output saved at: {}".format(output_file))
    copy_to_systemdb = input("Do you want to copy to {}:[y/n]".format(systemd_path))
    if copy_to_systemdb.upper() == "Y":
        systemd_service_file = os.path.join(systemd_path,output_filename)
        shutil.copy(output_file,systemd_service_file)
        if not os.path.exists(systemd_service_file):
            raise Exception("failed to copy {} to {}",output_filename,systemd_path)
        print("1. Use systemctl daemon-reload")
        print("2. Then systemctl start {}".format(output_filename))

if __name__ == "__main__":
    main()
