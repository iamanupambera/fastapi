from app.models.task import Task

class TaskRepository:
    def __init__(self):
        self.__store: dict[str, Task] = {}

    def get_all(self) -> list[Task]:
        return list(self.__store.values())

    def get_by_id(self, task_id: str) -> Task | None:
        return self.__store.get(task_id)

    def create(self, task: Task) -> Task: 
        self.__store[task.id] = task
        return task 
    
    def update(self, task_id: str, data: dict) -> Task | None:
        task = self.__store.get(task_id)

        if task is None:
            return None
        
        task.title = data.get("title", task.title)
        task.description = data.get("description", task.description)
        return task
        
    def delete(self, task_id: str) -> Task | None:
        task = self.__store.get(task_id)

        if task is None:
            return None

        del self.__store[task_id]
        return task
