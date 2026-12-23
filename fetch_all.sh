#!/bin/bash

# [ -z ${var+x} ] && echo "var is unset"

INPUT_PATH=$1
IN_PLACE_PATH= # some-path
MID_PATH="${IN_PLACE_PATH:-$PWD}"
PROJ_HOME="${INPUT_PATH:-$MID_PATH}"

declare -a repo_array=(
    # $PROJ_HOME/<some-repo>"
)

declare -a res_array=()
res_array+=("REPO","BRANCH","PUSH","PULL","ST")
res_array+=("","","","")

father_branch="main"

(( ${#repo_array[@]} == 0 )) && repo_array=($PROJ_HOME/*/)
# echo "${repo_array[*]}" && exit 0

for repo in "${repo_array[@]}"; do
    if [ -d $repo ]; then
    
        if ([ -d $repo/.git ] || [ -f $repo/.git ]); then
            current_st=$(git -C $repo status -su | wc -l)

            repo_name=$(basename `git -C $repo rev-parse --show-toplevel`)
            current_branch=$(git -C $repo branch --show-current)

            if [ $1 ]; then
                git -C $repo fetch --all -q
            fi

            push_count=$(git -C $repo rev-list --count @{upstream}..$current_branch)
            pull_count=$(git -C $repo rev-list --count $current_branch..@{upstream})

            if [ $pull_count -ne 0 ]; then
                if [ $2 ]; then
                    echo ""
                    echo "PULL FROM: "$repo_name" "$current_branch
                    git -C $repo pull --no-rebase --ff --no-edit origin
                fi
            fi
            # if [ $(git -C $repo ls-remote --heads origin refs/heads/$father_branch | wc -l) -eq 1 ]; then
            #     if [ $current_st -eq 0 ]; then

            #         git -C $repo checkout $father_branch

                    # father_ctpull=$(git -C $repo rev-list --count $(git -C $repo branch --show-current)..@{upstream})

            #         # TODO: flag
            #         # if [ $father_ctpull -ne 0 ]; then
            #         #     git -C $repo pull origin
            #         # fi

            #         git -C $repo checkout -q -
            #         # TODO: confirm if merge is fast forward and if so merge
            #     fi
            # fi


            push_count_str=$( [ $push_count -eq 0 ] && echo "" || echo $push_count )
            pull_count_str=$( [ $pull_count -eq 0 ] && echo "" || echo $pull_count )
            current_st_str=$( [ $current_st -eq 0 ] && echo "" || echo $current_st )

            # "REPO","BRANCH","PUSH","PULL","ST"
            res_array+=("$repo_name","$current_branch","$push_count_str","$pull_count_str","$current_st_str")

        else 
            echo ".git dir or file not found: "$repo
        fi 
    
    else
        echo "Not found: "$repo
    fi

done

printf '%s\n' "${res_array[@]}" | column -t -s ","