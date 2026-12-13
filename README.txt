JARVIS  |  Windows 10/11 x64  |  English

1. Extract the full folder to a permanent location, e.g. Documents\Jarvis.
   Run Setup.cmd as your normal user. It uses Python 3.12 or an existing
   3.11, creates .venv and downloads speech dependencies and tiny.en.
   Keep FreeLLMAPI open with a working provider. Enter the unified key
   from Keys in the masked field. Choose Test and save. Adjust the port
   if needed. Run Setup Chat.cmd to reconfigure. Setup needs internet.
   Windows protects settings with DPAPI. To forget them, close Jarvis
   and delete %LOCALAPPDATA%\JarvisVoice\router.bin.
   Disable startup in the previous version and close it before upgrading.
   Keep folders separate. Copy trusted shortcuts as needed.
2. Wait for the wake word status. Click Test voice. Select a microphone,
   click Test mic and speak during the five-second test. Read the transcript.
   Test mode does not execute commands. Device selection resets on restart,
   so set your preferred Windows default input for automatic startup.
3. Try these, pausing after each spoken reply.
   Jarvis, open Gmail.
   Open my calendar.
   Ultron, launch Chrome.
   Open calculator.
   Search YouTube for Python tutorials.
   Search Gmail for internship.
   What time is it?
   Explain recursion in simple terms.
   Can you give me an example?
   Go to sleep.
4. Check Start minimized at Windows sign-in. Minimize to keep running.
   Closing the window exits. Use Start.cmd to reopen. Sign-in runs a
   shortcut for your user. The assistant cannot wake a sleeping computer.
   After resume, pause and resume the mic if Windows changed audio devices.
   Uncheck startup before moving or deleting the folder. To remove manually,
   press Win+R, enter shell:startup and remove JarvisLocalVoice.lnk.
   
More apps
Built in: Chrome, Edge, Firefox (standard paths), default browser, Paint,
Notepad, Calculator, File Explorer, Google, Google Drive, Gmail, Calendar,
Google Meet, Outlook, GitHub and YouTube. Copy trusted Windows .lnk app
shortcuts into Shortcuts next to assistant.py. For example, name one
Spotify.lnk and say "Jarvis, open Spotify". Avoid administrative shortcuts.
Only use names you can pronounce. Google services use your browser login.
This version cannot read or send emails, create events or operate arbitrary
screens. AI answers can be inaccurate. They cannot invoke commands.

Privacy and controls
When enabled, nearby voices can activate commands. Speech is transcribed
locally to detect wake words. No audio files are saved by the app. The
visible session log lasts until exit. FreeLLMAPI may forward questions to cloud providers along with the last
six exchanges. Go to sleep clears chat context and returns to wake listening.
Pause mic stops automatic capture. Test mic explicitly samples even if
paused. Typed requests work without a wake word. Browser searches leave
the computer. A follow-up can be spoken for 20 seconds after a reply.
Wait until speaking finishes. Long utterances are cut at about 20 seconds.

Troubleshooting
Allow desktop apps microphone access in Windows privacy settings. Use the
input meter, try a headset or change the Windows input volume. Speak the
wake word and action together in a quiet room. If a device fails, select
a different input and press Resume mic. For missing DLLs check Microsoft's
Visual C++ 2015-2022 x64 runtime. Run Setup.cmd again for incomplete downloads.
If winget is unavailable, install 64-bit Python 3.12 from python.org with
the launcher and Tcl/Tk. Check provider limits and costs in FreeLLMAPI.
Run Setup Chat.cmd again if needed. For diagnostics, in this folder run
.venv\Scripts\python.exe assistant.py from Command Prompt.
Run .venv\Scripts\python.exe -m unittest -v for simulated tests.
