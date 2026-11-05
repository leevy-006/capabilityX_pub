import psutil
from common.utils.logger import LOGGER_INFO, LOGGER_DEBUG, LOGGER_WARNING, LOGGER_ERROR

def get_capxApp_main_pid():
    all_processes = psutil.process_iter()
    process_name = "CapxCollabHost.exe"
    hosted_processes = []
    for process in all_processes:
        try:
            process_info = process.as_dict(attrs=['name', 'cmdline'])
            if process_info['name'] == process_name and any('Hosted=true' in cmd for cmd in process_info['cmdline']):
                hosted_processes.append(process)
        except psutil.NoSuchProcess:
            pass

    if hosted_processes:
        desired_process = hosted_processes[0]
        LOGGER_INFO(f"capxApp main process found: {desired_process.name()} (PID: {desired_process.pid})")
    else:
        LOGGER_ERROR("capxApp main process not found")
        return None

    return desired_process.pid

def get_capxApp_media_pid():
    all_processes = psutil.process_iter()
    process_name = "CapxCollabHost.exe"
    hosted_processes = []
    for process in all_processes:
        try:
            process_info = process.as_dict(attrs=['name', 'cmdline'])
            if process_info['name'] == process_name and any('media' in cmd for cmd in process_info['cmdline']):
                hosted_processes.append(process)
        except psutil.NoSuchProcess:
            pass

    if hosted_processes:
        desired_process = hosted_processes[0]
        LOGGER_INFO(f"capxApp media process found: {desired_process.name()} (PID: {desired_process.pid})")
    else:
        LOGGER_ERROR("capxApp media process not found")
        return None

    return desired_process.pid

if __name__ == "__main__":
    get_capxApp_main_pid()
    get_capxApp_media_pid()