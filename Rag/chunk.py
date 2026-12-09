


def get_chunks(document,file_name):
    lines=document.splitlines()
    lines=[line.strip() for line in lines if line.strip()]
    section=""
    result={}
    k=1
    for index,line in enumerate(lines):
        if index<3:
            continue
        if line[0]=="#":
            section=str(k)
            k+=1
               
        else:
            result[line]=[file_name,section]

    return result


def  chunk_list(policy_dir):
    result={}
    chunk_list=[]
    for file in policy_dir.iterdir():

        if file.is_file() and file.suffix.lower() in [".md", ".txt"]:

            with open(file, "r", encoding="utf-8") as f:
                document = f.read()
            lines=document.splitlines()
            lines=[line.strip() for line in lines if line.strip()]
            section=""

            k=1
            for index,line in enumerate(lines):
                if index<3:
                    continue
                if line[0]=="#":
                    section=str(k)
                    k+=1
                        
                else:
                    result[line]=[file.name[:-3],section]
                    chunk_list.append(line)
    
    return result,chunk_list         
                        

           
# dir=pathlib.Path(__file__).resolve().parent.parent/"Policies"
# print(len(chunk_list(dir)))