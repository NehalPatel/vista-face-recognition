# Face Management Page - Documentation

## Overview

The Face Management page allows you to view, edit, and manage all detected faces in the VISTA system. You can update unknown face tags with real names, and the system will automatically update all instances across the database.

## Access

Navigate to: **http://localhost:5000/faces**

Or click the **"👤 Manage Faces"** button in the main interface header.

## Features

### 📊 Statistics Dashboard
- **Known Faces** - Total number of identified persons
- **Unknown Faces** - Total number of unidentified faces
- **Total Faces** - Combined count

### 🗂️ Tabbed Interface
- **All Faces** - View both known and unknown faces together
- **Known Only** - View only identified persons
- **Unknown Only** - View only unidentified faces

### 👤 Face Cards

Each face is displayed in a card showing:
- **Face image** (cropped from detection)
- **Name or Tag ID** (e.g., "John Doe" or "U0001")
- **Badge** indicating type (Known/Unknown)
- **Edit controls** (for unknown faces only)

## How to Use

### View All Faces

1. Open the Face Management page
2. Browse through all detected faces
3. Use tabs to filter by type (All/Known/Unknown)

### Update Unknown Face with Real Name

1. Find the unknown face card (shows tag like "U0001")
2. Enter the person's real name in the input field
3. Click **"✓ Update"** button
4. The system will:
   - Update the database
   - Move the face from unknown to known
   - Update all previous detections with the new name
   - Refresh the page to show changes

**Example:**
```
Before: U0001
Enter: "John Smith"
After: John Smith (now appears in Known Faces)
```

### Delete a Face

1. Find the face card you want to delete
2. Click **"🗑️ Delete"** button
3. Confirm the deletion
4. The system will:
   - Remove from database
   - Delete the face image
   - Delete the embedding file
   - Refresh the page

## API Endpoints

### GET `/api/faces`
Returns all known and unknown faces with their images.

**Response:**
```json
{
  "known": [
    {
      "name": "John Doe",
      "image": "face_images/known/john_doe.jpg",
      "embedding_path": "data/embeddings/known/john_doe.npy"
    }
  ],
  "unknown": [
    {
      "tag_id": "U0001",
      "image": "face_images/unknown/face_U0001.jpg",
      "embedding_path": "data/embeddings/unknown/face_U0001.npy"
    }
  ]
}
```

### POST `/api/faces/update`
Update an unknown face tag with a real name.

**Request:**
```json
{
  "tag_id": "U0001",
  "new_name": "John Smith"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Successfully updated U0001 to John Smith"
}
```

### POST `/api/faces/delete`
Delete a face from the database.

**Request:**
```json
{
  "identifier": "U0001",
  "type": "unknown"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Successfully deleted U0001"
}
```

## What Happens When You Update a Tag

When you update an unknown tag (e.g., "U0001") with a real name (e.g., "John Smith"):

1. **Database Update**
   - Tag is removed from `unknown_faces`
   - Name is added to `known_faces`
   - Embedding path is preserved

2. **File System Update**
   - Face image moves from `data/unknown_faces/` to `data/known_faces/`
   - Filename changes from `face_U0001.jpg` to `john_smith.jpg`
   - Embedding file remains in place

3. **Future Recognition**
   - All future detections will use the real name
   - The face will appear in "Known Faces" tab
   - Previous video results remain unchanged (stored in JSON)

## Color Coding

- **🟢 Green Badge** - Known Face (has a real name)
- **🟠 Orange Badge** - Unknown Face (has a tag ID)

## Empty States

### No Known Faces
Shows message: "No known faces yet. Add faces to data/known_faces/ directory."

### No Unknown Faces
Shows message: "No unknown faces detected yet. Process a video to detect faces."

### No Faces at All
Shows message: "No faces detected yet. Process a video to get started!"

## Tips

1. **Batch Updates** - Update multiple unknown faces at once by processing them one by one
2. **Naming Convention** - Use clear, consistent names (e.g., "John Smith" not "john" or "JS")
3. **Verification** - Check the face image before updating to ensure correct identification
4. **Backup** - The system automatically moves files, but consider backing up `face_db.json` before bulk operations

## Workflow Example

### Scenario: Processing a Sports Video

1. **Process Video**
   - Upload football match video
   - System detects 50 faces
   - 5 are known players, 45 are unknown (U0001-U0045)

2. **Identify Unknown Faces**
   - Go to Face Management page
   - Click "Unknown Only" tab
   - See 45 unknown faces with tag IDs

3. **Update Known Players**
   - Find U0001 (recognize as Cristiano Ronaldo)
   - Enter "Cristiano Ronaldo" and click Update
   - Find U0002 (recognize as Lionel Messi)
   - Enter "Lionel Messi" and click Update
   - Continue for other known players

4. **Result**
   - Now have 10 known faces (5 original + 5 updated)
   - 40 unknown faces remain (U0003-U0045, excluding updated ones)
   - Future videos will recognize these 10 players automatically

## Troubleshooting

### Face Image Not Showing
- Ensure the face was detected and saved during video processing
- Check `data/unknown_faces/` or `data/known_faces/` directories
- Refresh the page

### Update Not Working
- Ensure you entered a valid name (not empty)
- Check browser console for error messages
- Verify the tag ID exists in the database

### Delete Not Working
- Confirm you have write permissions to the data directories
- Check if files are not locked by another process
- Verify the face exists in the database

## Integration with Main System

The Face Management page integrates seamlessly with the main video processing:

1. **After Processing** - All detected faces appear in Face Management
2. **Update Names** - Updated names are used in future video processing
3. **Persistent Storage** - All changes are saved to `face_db.json`
4. **Automatic Matching** - Known faces are automatically recognized in new videos

## Security Notes

- This is a development interface (not production-ready)
- No authentication required (add if deploying publicly)
- File operations are performed server-side
- Input validation is basic (enhance for production)

## Future Enhancements

Potential improvements:
- Bulk update multiple faces at once
- Search/filter faces by name or tag
- Face similarity grouping
- Export face database to CSV
- Import known faces from CSV
- Face merge functionality (combine duplicates)
- Undo/redo operations
- Activity log for all changes

---

**Enjoy managing your face database with ease!** 🎉
