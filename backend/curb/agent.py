from curb.llm.base import LLMProvider

class Agent:
    def __init__(self,llm:LLMProvider):
        self.llm=llm

    def run(self, message:str):
        return self.llm.generate(message)