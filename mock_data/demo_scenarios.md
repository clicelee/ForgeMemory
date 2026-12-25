# 🎤 ForgeMemory Demo Scenarios

With the new unified "Capture Knowledge" form, you can now seamlessly combine text instructions with an audio recording or file upload in one single submission.

## Scenario 1: The Machine Sound Diagnostic

**Context**: You hear a weird noise coming from the machine, and you want to record the sound while typing out the instructions for what to do when this sound occurs.

**Step-by-Step on the Capture Page**:
1. **Title**: "Press Machine Grinding Noise"
2. **Category**: "Maintenance"
3. **Instructions / Notes**:
   > "If the machine makes this high-pitched grinding sound, it's usually bearing wear. Don't run it any longer or you'll damage the shaft. First, check bolt 3 on the main housing. If it's loose, the bearing might still be okay. If it's tight, the bearing is shot and needs replacing."
4. **Attachment**: 
   - Click **Record Machine Sound** (the mic button) and play the `mock_data/audio/bearing_wear_high.wav` file near your microphone, OR
   - Drag and drop `mock_data/audio/bearing_wear_high.wav` into the upload zone.
5. **Submit**: Click **Save Knowledge**.

*Result*: The backend extracts audio features from the sound, transcribes any spoken words, and combines it with your typed notes to create a rich, searchable knowledge entry.

---

## Scenario 2: Loose Bolt Knocking Noise

**Context**: A rhythmic knocking or clanking is coming from the conveyor assembly. You want to record the specific rhythm of the knock and provide instructions on how to secure the assembly without stripping the bolts.

**Step-by-Step on the Capture Page**:
1. **Title**: "Conveyor Assembly Knocking"
2. **Category**: "Maintenance"
3. **Instructions / Notes**:
   > "If you hear this rhythmic clanking, it means the primary mounting bolts on the conveyor chassis have vibrated loose. Stop the line immediately. Use a torque wrench set to 45 ft-lbs. DO NOT use an impact driver or you will strip the threads on the aluminum housing. Tighten bolts 1 through 4 in a star pattern."
4. **Attachment**: 
   - Click **Record Machine Sound** (the mic button) and play the `backend/static/audio/loose_bolt_knocking.wav` file near your microphone, OR
   - Drag and drop `backend/static/audio/loose_bolt_knocking.wav` into the upload zone.
5. **Submit**: Click **Save Knowledge**.

*Result*: The acoustic signature of the "knock" is saved to the vector database, paired directly with the torque specifications and the warning about the impact driver.

---

## Scenario 3: The Hydraulic Leak Voice Note

**Context**: You just fixed a leak. Your hands are greasy, so you use the voice recorder to explain what happened, and you jot down a quick note for the AI to categorize it.

**Step-by-Step on the Capture Page**:
1. **Title**: "Line 4 Press Hydraulic Leak"
2. **Category**: "Safety"
3. **Instructions / Notes**:
   > "Line 4 Return Line Leak - Quick Fix"
4. **Attachment**:
   - Click **Record Machine Sound**. Speak into the microphone:
   > "Hey, this is Bob. I noticed some fluid pooling near the base of the Line 4 press. It wasn't the main hose, just a loose fitting on the return line. If you see this again, don't over-tighten it with a power tool; you'll strip the threads. Just use a standard 14mm wrench and give it a quarter turn. Also, make sure the pressure gauge is showing below 40 PSI before you touch it, or you're gonna get a face full of oil."
5. **Submit**: Click **Save Knowledge**.

*Result*: The AI transcribes Bob's voice, extracts the technical steps, and combines it with his short text note.

---

## Scenario 4: Uploading an Old Manual (File Upload)

**Context**: You have an old troubleshooting text file or CSV that you want to dump into the new system.

**Step-by-Step on the Capture Page**:
1. **Title**: "Historical Bearing Troubleshooting"
2. **Category**: "Maintenance"
3. **Instructions / Notes**:
   > "These are the old legacy notes from 2018 regarding bearing issues. Adding this to the new database."
4. **Attachment**:
   - Drag and drop `mock_data/bearing_troubleshooting.txt` into the upload zone.
5. **Submit**: Click **Save Knowledge**.

*Result*: The system parses the text file and merges it with the contextual notes you provided.

---

## Scenario 5: Find the Incident Again

**Context**: The next shift hears the same noise and wants to know what happened last time.

**Step-by-Step**:
1. Save Scenario 1 or 2 first, so that its recording is in the library.
2. Open the **Assistant** page and record the same sound again: play the saved file near your microphone.
3. Send the recording without any text.

*Result*: The assistant shows the saved incident first, with its instructions, and asks for the machine ID and the current symptom.
