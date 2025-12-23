from __future__ import annotations

import re
import json
from typing import Union

from agentverse.parser import OutputParser, LLMResult

# from langchain.schema import AgentAction, AgentFinish
from agentverse.utils import AgentAction, AgentFinish

from agentverse.parser import OutputParserError, output_parser_registry


@output_parser_registry.register("recommender")
class RecommenderParser(OutputParser):
    def parse(self, text: LLMResult) -> Union[AgentAction, AgentFinish]:
        cleaned_output = text.strip()
        cleaned_output = re.sub(r"\n+", "\n", cleaned_output)
        try:
            ans_begin = cleaned_output.index('Choice') + len('Choice:')
        except:
            print(cleaned_output)
            print("!!!!!")
        ans_end = cleaned_output.index('Explanation')
        rat_begin = cleaned_output.index('Explanation') + len('Explanation:')
        ans = cleaned_output[ans_begin:ans_end].strip()
        rat = cleaned_output[rat_begin:].strip()
        if ans == '' or rat == '':
            raise OutputParserError(text)
        return ans, rat

    def parse_backward(self, text: LLMResult) -> Union[AgentAction, AgentFinish]:
        cleaned_output = text.strip()
        cleaned_output = re.sub(r"\n+", "\n", cleaned_output)
        # ans_begin = cleaned_output.index('Reasons: ') + len('Reasons: ')
        # ans_end = cleaned_output.index('Reflections')
        rat_begin = cleaned_output.index('Updated Strategy') + len('Updated Strategy:')
        # ans = cleaned_output[ans_begin:ans_end].strip()
        rat = cleaned_output[rat_begin:].strip()
        return rat


    def parse_summary(self, text: LLMResult) -> Union[AgentAction, AgentFinish]:
        cleaned_output = text.strip()
        cleaned_output = re.sub(r"\n+", "\n", cleaned_output)
        return cleaned_output.strip()

    def parse_evaluation(self, output):
            # 1. 简单的预处理
            cleaned_output = output.strip()
            
            # 2. 尝试定位 "Rank:" 或 "Rank: {"
            if 'Rank:' in cleaned_output:
                ans_begin = cleaned_output.find('Rank:') + len('Rank:')
                content = cleaned_output[ans_begin:].strip()
                # 如果有花括号，去掉它
                if content.startswith('{') and content.endswith('}'):
                    content = content[1:-1]
            else:
                # 3. 【核心修复】如果没有找到 "Rank:"，尝试直接找以数字开头的行
                # 假设 LLM 直接输出了 "1. Item A \n 2. Item B"
                lines = cleaned_output.split('\n')
                valid_lines = []
                for line in lines:
                    line = line.strip()
                    # 检查是否以 "1.", "2." 等数字开头
                    if len(line) > 0 and line[0].isdigit():
                        valid_lines.append(line)
                
                # 如果找到了数字列表，直接返回，不再走后面的切片逻辑
                if valid_lines:
                    return valid_lines
                
                # 如果实在找不到，就默认从头开始（死马当活马医）
                content = cleaned_output

            # 4. 按行分割
            ans = content.strip().split('\n')
            
            # 5. 二次清洗：过滤掉不含标题的空行或废话
            final_ans = []
            for line in ans:
                line = line.strip()
                # 只保留看起来像排名的行 (比如 "1. Title")
                if len(line) > 0 and line[0].isdigit():
                    final_ans.append(line)
                    
            return final_ans if final_ans else ans


@output_parser_registry.register("useragent")
class UserAgentParser(OutputParser):
    def parse(self, text: LLMResult) -> Union[AgentAction, AgentFinish]:
        cleaned_output = text.strip()
        cleaned_output = re.sub(r"\n+", "\n", cleaned_output)
        return cleaned_output.strip()


    def parse_summary(self, text: LLMResult) -> Union[AgentAction, AgentFinish]:
        cleaned_output = text.strip()
        cleaned_output = re.sub(r"\n+", "\n", cleaned_output)
        return cleaned_output.strip()

    def parse_update(self, text: LLMResult) -> Union[AgentAction, AgentFinish]:
        cleaned_output = text.strip()
        cleaned_output = re.sub(r"\n+", "\n", cleaned_output)
        try:
            rat_begin = cleaned_output.index('My updated self-introduction') + len('My updated self-introduction:')
        except:
            print(cleaned_output)
        rat = cleaned_output[rat_begin:].strip()
        return rat


@output_parser_registry.register("itemagent")
class ItemAgentParser(OutputParser):
    def parse(self, text: LLMResult) -> Union[AgentAction, AgentFinish]:
        cleaned_output = text.strip()
        cleaned_output = re.sub(r"\n+", "\n", cleaned_output)
        try:
            ans_begin = cleaned_output.index('The updated description of the first CD') + len(
                'The updated description of the first CD') + 4
        except:
            print(cleaned_output)
        try:
            ans_end = cleaned_output.index('The updated description of the second CD')
        except:
            print(cleaned_output)
        rat_begin = cleaned_output.index('The updated description of the second CD') + len(
            'The updated description of the second CD') + 4
        ans = cleaned_output[ans_begin:ans_end].strip()
        rat = cleaned_output[rat_begin:].strip()
        if ans == '' or rat == '':
            raise OutputParserError(text)
        return ans, rat

    def parse_pretrain(self, text: LLMResult) -> Union[AgentAction, AgentFinish]:
        cleaned_output = text.strip()
        cleaned_output = re.sub(r"\n+", "\n", cleaned_output)
        ans_begin = cleaned_output.index('CD Description: ') + len('CD Description: ')
        ans = cleaned_output[ans_begin:].strip()
        return ans

    def parse_aug(self, text: LLMResult) -> Union[AgentAction, AgentFinish]:
        cleaned_output = text.strip()
        cleaned_output = re.sub(r"\n+", "\n", cleaned_output)
        ans_begin = cleaned_output.index('Speculated CD Reviews: ') + len('Speculated CD Reviews: ')
        ans = cleaned_output[ans_begin:].strip()
        return ans


