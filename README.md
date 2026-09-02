# dumdrum

dumdrum is a dum lil drum machine.

This is intended to be used on a [PiSound](https://blokas.io/pisound/).

I built this so that I could run my sequencer (a Korg SQ-64) into the PiSound
and get any kind of drum sounds I want from it.

## how to use

You'll need to populate your config first. Read the [next
section](#samples-and-configuration) for that. If you don't like reading, you
can just do this:

```bash
cp config-template.yaml config.yaml
```

Once you have your config dialed and the samples loaded, and your config dialed
in, do this (from repo root):

```bash
pip install -e . --break-system-packages
```

(You could also do this in a venv and not have to use the
`--break-system-packages` flag.)

Then, from the same directory, invoke it with:

```bash
python -m dumdrum
```

If you got all your ins and outs dialed, you should hear sound!

## samples and configuration

### populating `config.yaml`

There's a default config to get you started. Run this from repo root:

```bash
cp config-template.yaml config.yaml
```

Now update that `config.yaml`.

The comments in that YAML file are pretty clear. Put samples in the folder, add
stuff to the `drum_machines` map, and [configure your MIDI
notes](#configure-midi-notes).

All your _own_ samples should live in the `samples` directory. That directory is
gitignore'd. If you start putting samples in there and wanna use them, you'll
need to update the `sample_base_dir` in the `config.yaml`

One thing you may need to change is the `midi_source` and `audio_dest` keys. Use
this handy command to see what's what on the machine your running dumdrum on:

```bash
python -m dumdrum --list-ports
```

### gettting drum samples

If you have ableton, you can take the files from there. Because of cOpYRiGhT
lAwS I can't host those samples here.

This repository has some default samples that are taken from [CC0-licensed 808
kit](https://github.com/Boochi44/free-drum-samples).

If you have ableton, you can follow the next sections to get drum samples.

### getting drum samples from Ableton

1. open Ableton and make a new project
1. load the kit you want into a drum rack
3. collect all the samples into one folder
    - go to _File > Manage Files > Collect All and Save_
      - might be under _Manage Project_ depending on your Ableton version
    - this will copy every sample the kit actually uses into a local
      `Samples/Imported` folder next to your Ableton project.
4. find the files in the project folder
    - open up your file browswer (on your OS, not in Ableton)
    - navigate to that project's `Samples/Imported`
    - they should all be in there
    - if they're not, maybe you forgot to click save or something?
5. copy them into the `samples/` folder (in this repository)

### configure MIDI notes

Run this:

```bash
python -m dumdrum --listen
```

Trigger MIDI notes and line them up in the config as needed.

