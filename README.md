# Welcome to Beastsite 4.1!

## Start Here

This is the fourth major iteration of the Beast website, whose current version
can be viewed [here](https://www.mit.edu/~beast). Compared to the previous
version of the website, this version simplifies a lot of the CSS with Bootstrap
and cleans up the JavaScript with jQuery.

The purpose of this README is to make sure we have a continuation of knowledge
between older and newer generations of Beasties. **Please add/edit/remove
anything you think can help future Beasties (or your future self) understand it
more easily!**

If you don't want to download the entire repo (repository) to update the README,
you can click the little pencil icon and edit it directly on GitHub in your web
browser.

## Getting Started

The source code (text files) for the beast website is stored in a git
repository, which is hosted on GitHub (one of many "git remotes"). To edit a
local copy of the files on your computer and merge changes, you'll need to use
git. You might find a guide, such as https://rogerdudler.github.io/git-guide/
useful for learning git operations.

You'll need to install a text editor to make changes to the code. There are
plenty to chose from, including notepad, textedit,
[lite-xl](https://lite-xl.com/), [vscode](https://code.visualstudio.com/),
[zed](https://zed.dev/), [sublime](https://www.sublimetext.com/),
[vim](https://www.vim.org/), [neovim](https://neovim.io/),
[emacs](https://www.gnu.org/software/emacs/),
[helix](https://helix-editor.com/), [kakoune](https://kakoune.org/),
[ngg](https://www.youtube.com/watch?v=xvFZjo5PgG0), etc. Some of these editors
are easier to use than others, and include features like an integrated ui for
git operations.

Once you have this repository cloned (git clone
git@github.com:beast-2e/beast-2e.github.io.git), the general workflow you'll
want to do to adding new features is:

```sh
git pull origin main # fetch and merge new changes made to the main branch on the origin remote (github)
git switch main # change to main branch (if you're not already on it)
git branch -c my-branch # create and switch to a new branch called my-branch, based off main
# make some changes
git add . # stage all your local changes (or git add path/to/my-file1 path/to/my-file2) to stage specific changes
git commit -m "here's what I changed..." # make a new commit to my-branch with your changes
# ^ if you make more changes, repeat these steps to commit them
git push -u origin my-branch # push my-branch to github, where you can open a pull request to merge it to main
```

In order to push to github, you'll need to be added to the beast-2e organization
on github.

## Structure

This website consists of [jinja2](https://jinja.palletsprojects.com/en/stable/)
templating files in [`templates/`](./templates), data files in
[`data/`](./data), images in [`images/`](./images), and a
[`build.py`](./build.py) script. `build.py` can be ran with several options, but
by default (`python3 build.py`) it will write an `out/` directory containing a
generated website.

### How do I add a new bio to the Beasties page?

The list of beasties is contained in
[`data/beasties.toml`](./data/beasties.toml). To add another entry, follow the
same format. To see _how_ this data is turned into a webpage, see the templating
code in [`templates/beasties.html`](./templates/beasties.html) and `build.py`.

The entries' `headshot_src` field should reference a valid image in `images/`.
To ensure the site loads quickly, we use the
[webp](https://developers.google.com/speed/webp) format and ensure each headshot
image is 600x600 resolution. From the images people submit, which vary in format
(jpg, png, etc) and size (some are _massive_, an old image was 10.8 mb), use
something like `magick` to convert them:

```bash
magick path/to/input/some-image-name -resize "600x600>" -quality 80 -define webp:method=6 images/some-image-name.webp
```

### How do I add a new quote to the quotes page?

See [`data/quotes.toml`](./data/quotes.toml)! Make sure to escape your quotes
with `\"` (not just `"`) so that the words are wrapped in visible quotes, which
is helpful to distinguish if a certain "quote" actually contains multiple
speakers.

### How can I test the site?

You can run `python3 build.py` and open the files inside `out/` in a browser,
or, for a more realistic test, run `python3 build.py --serve` and have the
website files served on `http://localhost:8000`.

### I'm stuck or have other questions!

Reach out to current members of Beast WebComm (beastsite at mit dot edu). We
also have a
[channel in the Beast Discord](https://discord.com/channels/631269317513707549/1016902588354007131)
that includes some alums who can also help.

## Athena

This website is hosted on athena, a computing cluster MIT students/faculty can
access. SIPB has a useful [guide](https://sipb.mit.edu/doc/using-athena/) to
working with athena, which explains how to log in and manage a locker. It's
strongly recommended you follow it if you've not used athena before.

The website deployment is stored in an athena locker (shared directory) which
can be accessed by members of the
[beastsite at mit dot edu](https://groups.mit.edu/webmoira/list/beastsite) moira
list. Once you're added to the list, you can access the site at
`/mit/beast/www`.

To change files on the actual deployed website (https://www.mit.edu/~beast), you
can edit them over ssh or copy them from a local directory. Here's a good
approach, which uses [rsync](https://linux.die.net/man/1/rsync), a file copying
tool:

```sh
python3 build.py # builds site files to out/
rsync -avh --delete out/ <kerb>@athena.dialup.mit.edu:/mit/beast/www # authenticates to athena and copies out/ to /mit/beast/www
```

To verify that your changes went through, visit the Beast website at
https://www.mit.edu/~beast (or, equivalently, https://web.mit.edu/beast/www).

Note that it may sometimes take a bit (maybe up to 30 minutes) for things to
show up even if you did everything correctly, so don't immediately lose hope if
nothing seems to have changed!
