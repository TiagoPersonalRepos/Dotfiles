#!/bin/env bash

del_branch() {
    git push -C $1 origin $2
    git branch -d $2
}

reset() {
    del_branch $1 "F"
    del_branch $1 "D"
    del_branch $1 "E"
    del_branch $1 "C"
    del_branch $1 "B"
    del_branch $1 "A"
}

reset "./fake_repo"