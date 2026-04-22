def file_reader_rev(filename, mode) -> str:
    with open(filename, mode) as our_file:
        file_content = our_file.read()
        print(f"file content is {file_content}")
        return file_content

def file_writer(filename, content, is_file_write=False, old_file_name=None):
    if is_file_write:
        if old_file_name is None:
            raise ValueError("old_file_name is required when is_file_write=True")

        content = file_reader_rev(filename, "r")

        with open(old_file_name, "w") as f:   
            f.write(content)

        return content

   
    with open(filename, "w") as f:
        f.write(content)
    return content




# writes "hello" into out.txt
file_writer("out.txt", "hello")

# copies abc.txt content into backup.txt
file_writer("abc.txt", "", is_file_write=True, old_file_name="backup.txt")





