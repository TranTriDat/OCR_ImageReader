# 1. Create new Python Virtal Environment, then install the packages in requirements file
Follow the instruction in Ubuntu_config.txt first then go back to this file
- Use this command on your cmd/shell to create new environment: python -m venv [name of environment]
- Use this command on your cmd/shell to activate your environment: .\[env folder]\Scripts\activate
- Use this command on your cmd/shell to deactivate your environment: deactivate
- Use this command on your cmd/shell to install needed packages: pip install -r requirements.txt 

# 2. OCR running
- input should be a folder contents images, for example: raw_images/CC_00xxxx.jpg ,etc.
- output will be 2 folders (CHUAKY, DAKY).

To run the code:

- python3 main.py --raw_images [raw images folder]