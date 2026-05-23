from os import path

RESULT_STORAGE_FORMAT = "stored {}.txt"
DEFAULT_SKIP_IF_EXISTS = False

def get_storage_path(name):
    return RESULT_STORAGE_FORMAT.format(name)

def store_printable_object(object, object_name, skip_if_exists=DEFAULT_SKIP_IF_EXISTS):
    storage_path = get_storage_path(object_name)
    if skip_if_exists and path.exists(storage_path):
        return
    
    with open(storage_path, mode="w", encoding="utf-8") as output_file:
        output_file.write(str(object))

def store_list_of_printable_objects(objects, list_name, skip_if_exists=DEFAULT_SKIP_IF_EXISTS):
    storage_path = get_storage_path(list_name)
    if skip_if_exists and path.exists(storage_path):
        return
    
    with open(storage_path, mode="w", encoding="utf-8") as output_file:
        for object in objects:
            output_file.write(str(object) + "\n")
