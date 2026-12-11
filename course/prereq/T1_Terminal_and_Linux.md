# T1 · Terminal and Linux

**Async, about 60 minutes** · Checked at the start of **C2**

## Goal

Move around, create and inspect files, search, chain commands, and understand environment variables, permissions and processes. Every later unit assumes this.

## Skip if

You can explain each line of the **Exercise** without running it.

## 1. Where am I, what is here

```bash
pwd                       # print working directory
ls -la                    # list everything, including hidden files (names starting with .)
cd ~/code                 # ~ is your home folder
cd ..                     # up one level;  cd -  goes back
mkdir -p ~/code/tier0     # -p creates missing parent folders
```

Paths: **absolute** start at `/` (`/home/sam/code`); **relative** start from where you are (`code/tier0`). Tab completes names; the up arrow repeats commands.

## 2. Files

```bash
touch notes.txt           # create an empty file
echo "line 3 jam" > notes.txt     # > overwrites
echo "line 2 ok" >> notes.txt     # >> appends
cat notes.txt             # print it;  less notes.txt  to scroll (q quits)
head -n 5 file; tail -n 5 file; tail -f app.log     # first/last lines; -f follows a growing log
cp a.txt b.txt; mv b.txt c.txt; rm c.txt            # copy, move/rename, delete (no recycle bin!)
rm -r folder              # delete a folder and everything in it. Read it twice before Enter.
```

## 3. Search and pipes

```bash
grep -n "jam" notes.txt           # lines containing "jam", with line numbers
grep -rn "OPENAI" .               # search every file below here
find . -name "*.py"               # files by name
cat notes.txt | grep jam | wc -l  # |  sends one command's output into the next: count matching lines
history | grep ssh                # what did I type last week?
```

## 4. Environment variables

Programs read settings from **environment variables**. This is exactly how `load_dotenv()` gives LangChain your key.

```bash
echo $HOME                        # read one
export SHIFT=night                # set one for this terminal session
python3 -c "import os; print(os.environ['SHIFT'])"   # child programs see it
env | grep SHIFT                  # list
echo $PATH                        # folders searched for commands, separated by :
which python3                     # which file runs when you type python3
```

Variables set with `export` vanish when the terminal closes. Permanent ones go in `~/.bashrc` (or `~/.zshrc` on macOS). Secrets go in a project's `.env`, never in `~/.bashrc` you might share.

## 5. Permissions

```bash
ls -l script.sh       # -rw-r--r--  owner can read/write; group and others read only
chmod +x script.sh    # make it executable, then run it:  ./script.sh
chmod 600 .env        # only you can read your secrets file
sudo apt install ...  # sudo = run as administrator. Only when you know why.
```

## 6. Processes and ports

A web app is a process listening on a **port**: Streamlit on 8501, FastAPI on 8000.

```bash
ps aux | grep streamlit       # find a running process
kill <PID>                    # stop it politely (kill -9 only if it ignores you)
Ctrl+C                        # stop the program running in this terminal
lsof -i :8501                 # who is using port 8501? ("address already in use" errors)
curl http://localhost:8000/health    # talk to a local web server from the terminal
```

## Exercise

Do this in `~/code/tier0`. Write down what each step printed.

```bash
mkdir -p ~/code/tier0 && cd ~/code/tier0
printf "line 3 jam\nline 2 ok\nline 3 belt worn\nline 1 ok\n" > shift_log.txt
grep "line 3" shift_log.txt | wc -l
export LOG_LEVEL=DEBUG && python3 -c "import os; print(os.environ.get('LOG_LEVEL'))"
printf '#!/bin/bash\necho "Hello from $USER on $(hostname)"\n' > hello.sh
./hello.sh                 # fails: why?
chmod +x hello.sh && ./hello.sh
python3 -m http.server 8123 &     # & runs it in the background
curl -s localhost:8123 | head -3
kill %1                    # stop the background job
```

## Security note

Never paste a command from the internet that you cannot explain, especially with `sudo`, `rm -rf` or `curl ... | sh`. (We used `curl ... | sh` once in T0, from the tool's official site.)

## Done when

- [ ] The exercise runs and you can explain every line.
- [ ] You can find and stop a process that holds a port.

## Be ready to answer

1. What is the difference between `>` and `>>`?
2. How does `OPENAI_API_KEY` in `.env` reach the LangChain code?
3. `streamlit run` says the port is in use. What do you do?
