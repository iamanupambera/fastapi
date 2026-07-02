class Task:
    def __init__(self, id: str, title: str, description: str) -> None: 
        self.id = id
        self.title = title
        self.description = description

    def __repr__(self) -> str:
        return f"<Task(id='{self.id}', title='{self.title}', description='{self.description}')>"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
        }
