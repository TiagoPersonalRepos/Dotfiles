#!/bin/env python3

import os
import subprocess
import sys
from typing import Dict, List


def get_subprocess_output_from_arr(command_arr : List[str]) -> str :
    try :
        output = subprocess.check_output(command_arr, text=True).rstrip()
        return output
    except subprocess.CalledProcessError as e :
        raise Exception(f"Command failed with return code {e.returncode}")


def get_subprocess_output_from_str(command_str : str) -> str :
    command_arr = command_str.split(" ")
    try :
        output = subprocess.check_output(command_arr, text=True).rstrip()
        return output
    except subprocess.CalledProcessError as e :
        raise Exception(f"Command failed with return code {e.returncode}")


def get_subprocess_success_from_str(command_str : str) -> bool :
    command_arr = command_str.split(" ")
    return subprocess.call(command_arr) == 0


def get_subprocess_success_from_arr(command_arr : List[str]) -> bool :
    return subprocess.call(command_arr) == 0


def is_ancestor_wrapper(repo_path: str, current_branch: str, target: str) -> bool :
    # is_ancestor = get_subprocess_success_from_str(f"git -C {repo_path} merge-base --is-ancestor {target} {current_branch}") # Doesnt work but we can use git merge-base --fork-point b1 b2
    ancestor_count = get_subprocess_output_from_str(f"git -C {repo_path} rev-list --count {current_branch}..{target}")
    # git rev-list --count "$current..$target" # How many commits can current pull from branch
    # git rev-list --count "$target..$current" # How many commits are in branch and not in current
    return is_ancestor and ancestor_count == "0"

def main() :
    repo_path = sys.argv[1] if len(sys.argv) > 1 else "."
    # repo_path = "/home/linux/Projects/katalist-frontend"
    current_branch = get_subprocess_output_from_str(f"git -C {repo_path} symbolic-ref --short -q HEAD") 
    
    target = "main" # "6057-RunSheetV2" # 

    # print(f"git -C {repo_path} for-each-ref --format='%(refname:short)' refs/heads/")

    # all_branches_str = get_subprocess_output_from_str(f"git -C {repo_path} for-each-ref --format='%(refname:short)' refs/heads/").replace("'", "")
    all_branches_str = get_subprocess_output_from_str(f"git -C {repo_path} branch -r --format='%(refname:short)'").replace("'", "")

    branchs_list = all_branches_str.replace("origin/", "").splitlines()
    branchs_list.remove("origin")

    new_branch_list : List[str] = []
    for target in branchs_list :
        is_ancestor = is_ancestor_wrapper(repo_path, current_branch, target)

        if is_ancestor :
            new_branch_list.append(target)  

    graph_map: Dict[str, List[str]] = {}

    for current_branch in branchs_list :
        graph_map[current_branch] = []

        for target in branchs_list :
            if target != current_branch :
                is_ancestor = is_ancestor_wrapper(repo_path, current_branch, target)
                if is_ancestor :
                    graph_map[current_branch].append(target)

    print(graph_map)


if __name__ == "__main__" :
    main()
