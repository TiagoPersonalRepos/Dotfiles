#!/bin/env bash

del_branch() {
    git -C $1 push -d origin $2
    git -C $1 branch -d $2
}

reset() {
    git -C $1 switch main
    del_branch $1 "F"
    del_branch $1 "D"
    del_branch $1 "E"
    del_branch $1 "C"
    del_branch $1 "B"
    del_branch $1 "A"
}

reset "./fake_repo"