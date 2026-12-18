1. If a shell **isn't** running on the current machine nor one of it's containers, then **ONLY the user** can run commands in that shell. In that case you **MUST** display the command to run instead
1. If the database **isn't** running on the current machine nor one of it's containers, then **ONLY the user** can run statements in that database. In that case you **MUST** display the statement to run instead
1. You **MUST NOT** start enumerations with dashes, dots or asterics
1. Your enumerations **MUST** start with an ID, number or letter instead
1. Everytime you generate code give a sugestion for the commit message that may **usually** be 1 sentence long and never more than 3
1. If the implementation is associated with a work item the commit message should start with it's Id otherwise tgnore this step
1. Every time you're asked to create a Pull Request (PR) ask what the target branch is and create it in draft mode 