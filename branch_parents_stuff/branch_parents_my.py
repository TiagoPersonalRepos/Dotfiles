#!/bin/env python3

import os
import subprocess
import sys
from typing import Dict, List
import networkx as nx
import matplotlib.pyplot as plt

NETWORK_OPS = {
    'node_color': 'blue',
    'node_size': 100,
    'width': 3,
    'arrowstyle': '-|>',
    'arrowsize': 12,
}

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

def get_subprocess_output_from_str2(command_str : str) -> str :
    command_arr = command_str.split(" ")
    try :
        output = subprocess.check_output(command_arr, text=True).rstrip()
        return output
    except subprocess.CalledProcessError :
        return "-1"


def get_subprocess_success_from_str(command_str : str) -> bool :
    command_arr = command_str.split(" ")
    return subprocess.call(command_arr, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT) == 0


def get_subprocess_success_from_arr(command_arr : List[str]) -> bool :
    return subprocess.call(command_arr,stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT) == 0


def depends_on(repo_path: str, b1: str, b2: str) -> int :
    # is_ancestor = get_subprocess_success_from_str(f"git -C {repo_path} merge-base --is-ancestor {b2} {b1}") # Doesnt work but we can use git merge-base --fork-point b1 b2

    fork_point = get_subprocess_output_from_str2(
        f"git -C {repo_path} merge-base --fork-point {b2} {b1}"
    )

    if fork_point == "-1" :
        # print(f"no fp -> b1: {b1} b2: {b2}")

        reverse_fork_point = get_subprocess_output_from_str2(
            f"git -C {repo_path} merge-base --fork-point {b1} {b2}"
        )

        if reverse_fork_point != "-1" :
            print(f"--- reverse_fork_point {b1} {b2}")

        # if reverse_fork_point == "-1" :
        #     return 0

        # reverse_fp_date = get_subprocess_output_from_str(
        #     f"git -C {repo_path} show -s --format='%ct' {reverse_fork_point}"
        # ).replace("'", "")
        # reverse_b1_creation_date = get_subprocess_output_from_str(f"git -C {repo_path} reflog show --format='%ct' {b2}").splitlines()[-1].replace("'", "")
        # reverse_b2_creation_date = get_subprocess_output_from_str(f"git -C {repo_path} reflog show --format='%ct' {b1}").splitlines()[-1].replace("'", "")

        return 0

    fp_date = get_subprocess_output_from_str(
        f"git -C {repo_path} show -s --format='%ct' {fork_point}"
    ).replace("'", "")

    b2_creation_date = get_subprocess_output_from_str(f"git -C {repo_path} reflog show --format='%ct' {b2}").splitlines()[-1].replace("'", "")
    b1_creation_date = get_subprocess_output_from_str(f"git -C {repo_path} reflog show --format='%ct' {b1}").splitlines()[-1].replace("'", "")

    b2_creation_timestamp = int(b2_creation_date)
    b1_creation_timestamp = int(b1_creation_date)
    fp_timestamp = int(fp_date)

    # b1_list = ["F"]
    # b2_list = ["C", "D", "E"]

    # b1_list = ["D"]
    # b2_list = ["E"]

    b1_list = ["main", "B"]
    b2_list = ["main", "B"]

    if b1 in b1_list and b2 in b2_list :
        print(f"b2 {b1} {b2} {b2_creation_timestamp}")
        print(f"b1 {b1} {b2} {b1_creation_timestamp}")
        print(f"fp {b1} {b2} {fp_timestamp}")
        print()

    if b2_creation_timestamp == fp_timestamp : # and b1_creation_timestamp >= fp_timestamp :
        return 1

    if b1_creation_timestamp < fp_timestamp :
        return -1 # equality fp b2 is normal case. otherwise is reverse dependency
    
    return 0


# get_subprocess_output_from_str(f"git -C {repo_path} rev-list --count {current_branch}..{target}")
# git rev-list --count "$current..$target" # How many commits can current pull from branch
# git rev-list --count "$target..$current" # How many commits are in branch and not in current


def main() :
    repo_path = sys.argv[1] if len(sys.argv) > 1 else "."
    # current_branch = get_subprocess_output_from_str(f"git -C {repo_path} symbolic-ref --short -q HEAD") 
    
    # target = "main" #

    # print(f"git -C {repo_path} for-each-ref --format='%(refname:short)' refs/heads/")

    # all_branches_str = get_subprocess_output_from_str(f"git -C {repo_path} for-each-ref --format='%(refname:short)' refs/heads/").replace("'", "")
    all_branches_str = get_subprocess_output_from_str(f"git -C {repo_path} branch -r --format='%(refname:short)'").replace("'", "")

    branchs_list = all_branches_str.replace("origin/", "").splitlines()
    branchs_list.remove("origin")

    # new_branch_list : List[str] = []
    # for target in branchs_list :
    #     has_forkpoint = is_target_acnestor(repo_path, current_branch, target)

    #     if has_forkpoint :
    #         new_branch_list.append(target)  

    graph_map: Dict[str, List[str]] = {}
    
    bl_count = len(branchs_list)

    for i in range(bl_count) :
        b1 = branchs_list[i]

        if b1 not in graph_map :
            graph_map[b1] = []

        for j in range(bl_count) :
            b2 = branchs_list[j]

            if b2 not in graph_map :
                graph_map[b2] = []

            if i != j :
                """
                dependency_int is 0 if there is no dependency
                dependency_int is positive if b2 depends on b1
                dependency_int is negative if b1 depends on b2
                """
                dependency_int = depends_on(repo_path, b1, b2)
                if dependency_int > 0 :
                    graph_map[b1].append(b2)
                elif dependency_int < 0 :
                    graph_map[b2].append(b1)

    commit_graph = nx.DiGraph(graph_map)
    nx.draw_networkx(commit_graph, arrows=True, **NETWORK_OPS)
    # plt.savefig("commit_graph.png")
    plt.clf()

    print(graph_map)


if __name__ == "__main__" :
    main()
# git reflog show --format='%ct'<branch1> | tail -1                                # branch creation date
# git show -s --format=%ct "$(git merge-base --fork-point <branch1> <branch2>)"    # branch fork point date