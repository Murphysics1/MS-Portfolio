import subprocess
import sys

num_alpha = str(sys.argv[2])

def main():
    subprocess.run(["python","Steps\\B_import_and_format.py"])
    subprocess.run(["python","Steps\\C_filter_and_clean.py"])
    subprocess.run(["python","Steps\\D_poly_regressor_Python_1.0.0.py",num_alpha])

if __name__ == "__main__":
    main()