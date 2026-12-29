#!/bin/env bash

do_changes () {
    echo $2 >> $1/file.txt
    git -C $1 add file.txt
    git -C $1 commit -m $2
    git -C $1 push origin
}

my_main() {
    echo ""
    echo " 0 -----------------"
    git -C $1 switch main

    echo ""
    echo " 1 -----------------"

    git -C $1 switch -c "A"
    git -C $1 push -u origin "A"
    touch $1/file.txt

    do_changes $1 "A1"

    git -C $1 switch -c "B"
    git -C $1 push -u origin "B"

    do_changes $1 "B1"

    git -C $1 switch "A"
    do_changes $1 "A2"
    git -C $1 switch -

    git -C $1 switch -c "C"
    git -C $1 push -u origin "C"

    do_changes $1 "C1"

    git -C $1 switch "B"
    do_changes $1 "B2"
    git -C $1 switch -

    echo ""
    echo " 4 -----------------"
    git -C $1 switch -c "F"
    git -C $1 push -u origin "F"

    do_changes $1 "F1"
    do_changes $1 "F2"

    git -C $1 switch "C"
    do_changes $1 "C2"
    git -C $1 switch -

    echo ""
    echo " 5 -----------------"
    git -C $1 switch "C"
    git -C $1 switch -c "E"
    git -C $1 push -u origin "E"

    do_changes $1 "E1"

    git -C $1 switch "F"
    git -C $1 merge origin "E" # --no-edit
    read -p "Press any key when conflict is solved: " $any1
    git -C $1 switch -

    do_changes $1 "E2"

    echo ""
    echo " 6 -----------------"
    git -C $1 switch "C"

    do_changes $1 "C3"

    git -C $1 switch -c "D"
    git -C $1 push -u origin "D"
    do_changes $1 "D1"

    git -C $1 switch "C"
    do_changes $1 "C4"
    git -C $1 switch -

    git -C $1 switch "F"
    git -C $1 merge origin "D" # --no-edit
    read -p "Press any key when conflict is solved: " $any1
    git -C $1 switch - # TODO: confirm if ti should be D

    do_changes $1 "D2"
}

dirr="./fake_repo"

[-f $dirr/fake_repo_logs.txt ] && mv $dirr/fake_repo_logs.txt $dirr/fake_repo_logs_old.txt || touch $dirr/fake_repo_logs_old.txt
my_main $dirr | tee fake_repo/fake_repo_logs.txt

git -C $dirr switch "logs"
git -C $dirr add fake_repo_logs.txt
git -C $dirr commit -m "logs"
git -C $dirr push origin && rm $dirr/fake_repo_logs_old.txt
git -C $dirr switch -
