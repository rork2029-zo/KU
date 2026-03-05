import os
import re

#=== 입력 파일 구분 함수 ===
def get_file_type(filename):
    # 파일명에서 확장자 추출
    file_extension = filename.split('.')[-1].lower()

    if file_extension == "c":
        return "C"
    elif file_extension == "py":
        return "P"
    elif file_extension == "cpp":
        return "CPP"
    else:
        return "알 수 없는 파일 유형"


#=== 코드를 파일로 변환해서 저장하기 ===
def save_code_to_file(code, file_path):
    file_type = get_file_type(code)

    try:
        if file_type == 'P':
            with open(code, "r") as code_file:
                text_code = code_file.read()

                pattern = r'(\'\'\'(.*?)\'\'\'|"""(.*?)"""|#.*?(\n|$))'
                text_code = re.sub(pattern, '', text_code, flags=re.DOTALL)
                
            with open(file_path, 'w') as file:
                file.write(text_code)
            print(f"코드가 '{file_path}' 파일에 저장되었습니다.")
        elif file_type == 'C' or file_type == 'CPP':
            with open(code, "r") as code_file:
                text_code = code_file.read()

                pattern = r'(\/\/(.*?)(\n|$)|\/\*(.*?)\*\/)'
                text_code = re.sub(pattern, '', text_code, flags=re.DOTALL)
                
            with open(file_path, 'w') as file:
                file.write(text_code)
            print(f"코드가 '{file_path}' 파일에 저장되었습니다.")
        else:
            print('error')

    except Exception as e:
        print(f"파일 저장 중 오류가 발생했습니다: {e}")
    

#=== open, close 호출 횟수 비교 ===
def process_open_close_check(code, file_path):
    file_type = get_file_type(code)

    op_num = 0
    cl_num = 0

    op_list = []
    cl_list = []
    
    try:
        with open(file_path, 'r') as file:
            # 파이썬 파일인 경우
            if file_type == 'P':
                for line in file:
                    if 'open(' in line:
                        op_num += 1                     
                    if 'close(' in line:
                        cl_num += 1
            
            # C파일인 경우
            if file_type == 'C':
                for line in file:
                    if 'fopen(' in line:
                        op_num += 1
                        split_str = line.split('=')
                        param_str = split_str[0].split('*')
                        op_list.append(param_str[-1].strip())                   
                    if 'fclose(' in line:
                        cl_num += 1
                        cl_pattern = r'\((.*?)\)'
                        cl_list.extend(re.findall(cl_pattern, line))

        if op_num != cl_num:
            # find crash
            print("Warning: The number of 'open()' and 'close()' calls does not match.")
        else:
            #print(f"File was successfully opened and closed.")
            print("Func call num is Match !")
            for i in range (len(op_list)-1, -1, -1):
                for j in range (len(cl_list)-1, -1, -1):
                    if op_list[i] == cl_list[j]:
                        op_list.pop(i)
                        cl_list.pop(j)
                        break

            if(len(op_list) != 0 or len(cl_list) != 0):
                print("Warning: File I/O error.")

    except FileNotFoundError:
        print(f"'{file_path}' 파일을 찾을 수 없습니다.")
    except Exception as e:
        print(f"파일 처리 중 오류가 발생했습니다: {e}")

#=== alloc, free 호출 횟수 비교 ===
def process_memory_check(code, file_path):
    file_type = get_file_type(code)

    al_num = 0
    fr_num = 0
    al_param_list = []     # parameter name list
    fr_param_list = []
    
    try:
        if file_type == 'C':
            with open(file_path, 'r') as file:   
                # c       
                for line in file:
                    if 'calloc(' in line or 'malloc(' in line or 'realloc(' in line:
                        al_num += 1
                        split_str = line.split('=')
                        param_str = split_str[0].split('*')
                        al_param_list.append(param_str[-1].strip())

                    elif 'free(' in line:
                        fr_num += 1
                        fr_pattern = r'\((.*?)\)'
                        fr_param_list.extend(re.findall(fr_pattern, line))
            print('allocation count: ', al_num)
            print('free count: ', fr_num)
            if (al_num != fr_num):
                # find crash
                print("Warning: The number of 'allocation ()' and 'free()' calls does not match.")
            else:
                for i in range (len(al_param_list)-1, -1, -1):
                    for j in range (len(fr_param_list)-1, -1, -1):
                        if al_param_list[i] == fr_param_list[j]:
                            al_param_list.pop(i)
                            fr_param_list.pop(j)
                            break

                if(len(al_param_list) != 0 or len(fr_param_list) != 0):
                    print("Warning: Memory allocation error.")
                else: 
                    print("There is no error !")
        elif file_type == 'CPP':
            with open(file_path, 'r') as file:
                for line in file:
                    if 'new' in line:
                        al_num += 1
                        split_str = line.split('=')
                        param_str = split_str[0].split('*')
                        al_param_list.append(param_str[-1].strip())

                    elif 'delete' in line:
                        fr_num += 1
                        fr_param_list.append(line.split()[-1].strip(';'))
            print(al_param_list)
            print(fr_param_list)
            if (al_num != fr_num):
                # find crash
                print("Warning: The number of 'allocation ()' and 'free()' calls does not match.")
            else:
                print("Func call num is Match !")
                for i in range (len(al_param_list)-1, -1, -1):
                    for j in range (len(fr_param_list)-1, -1, -1):
                        if al_param_list[i] == fr_param_list[j]:
                            al_param_list.pop(i)
                            fr_param_list.pop(j)
                            break
                if(len(al_param_list) != 0 or len(fr_param_list) != 0):
                    print("Warning: Memory allocation error.")
    except FileNotFoundError:
        print(f"'{file_path}' 파일을 찾을 수 없습니다.")
    except Exception as e:
        print(f"파일 처리 중 오류가 발생했습니다: {e}")
    

# Fuzzing
def Fuzzer():
    # 현재 작업 위치와 저장할 변환 파일 위치 지정
    current_dir = os.getcwd()
    new_dirname = 'Fuzz test'
    new_dir = os.path.join(current_dir, new_dirname)
    if not os.path.exists(new_dir):
        os.mkdir(new_dir)

    # 입력 파일 - 사용자 입력필요
    target = input('Target File (Warning! It must exist on the same path): ')

    # 텍스트 변환 파일
    file_name = 'test.txt'
    new_dir = os.path.join(new_dir, file_name)

    print("\n\t========[Choose what you want to do!]========")
    print("\t|                                           |")
    print("\t|            1. Find File leak              |")
    print("\t|                                           |")
    print("\t|           2. Find Memory leak             |")
    print("\t|                                           |")
    print("\t=============================================")
    print("\t>>  ", end='')

    num = input()

    if(num == '1'):   # open - close ; 파일 누수
        save_code_to_file(target, new_dir)
        process_open_close_check(target, new_dir)

    elif(num == '2'):     # alloc ; 메모리 누수
        save_code_to_file(target, new_dir)
        process_memory_check(target, new_dir)

    else:
        print("Choose Again !")

Fuzzer()