from abc import ABC, abstractmethod
from curb.executions.models import ExecutionResult

class ExecutionEnvironment(ABC):
    @abstractmethod
    def start(self)->None:
        """Start the execution environment"""
        pass

    @abstractmethod
    def stop(self)->None:
        """Stop the execution environment without deleting the existing data"""
        pass

    @abstractmethod
    def execute(
        self,
        command:str,
        cwd:str ="/workspace",
        timeout: float =30.0
    )-> ExecutionResult:
        """Execute its command and return its structured result"""
        pass
