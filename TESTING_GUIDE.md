# SafeNest Features Testing Guide

## Quick Access URLs

| Feature | URL | Status |
|---------|-----|--------|
| Devices | http://localhost:8001/devices/ | ✅ Active |
| Energy | http://localhost:8001/energy/ | ✅ Active |
| Automation | http://localhost:8001/automation/ | ✅ Active |
| AI Assistant | http://localhost:8001/ai/ | ✅ Active |
| Architecture | http://localhost:8001/architecture/ | ✅ Active |
| Consultation | http://localhost:8001/consultation/ | ✅ Active |

---

## Feature Testing Instructions

### 1. Smart Devices (`/devices/`)

**Test Cases:**
1. **Search Functionality**
   - Type "light" in search box
   - Verify only light-related devices appear
   - Clear search to show all devices

2. **Filter by Status**
   - Click "Online" filter
   - Verify only online devices display
   - Click "Offline" to see offline devices
   - Click "All" to reset

3. **Device Control**
   - Click "On" button on any device
   - Verify button becomes active (highlighted)
   - Click "Off" to toggle
   - Check notification appears

4. **Responsive Design**
   - Resize browser to mobile width (375px)
   - Verify layout adapts properly
   - Check all buttons are clickable

---

### 2. Energy Monitoring (`/energy/`)

**Test Cases:**
1. **Time Filters**
   - Click "Day" filter
   - Verify chart updates with animation
   - Try "Week", "Month", "Year"
   - Check notification for each selection

2. **Device Consumption**
   - Click on any device consumption item
   - Verify notification shows device name
   - Check progress bars display correctly

3. **Energy Tips**
   - Click on any energy saving tip
   - Verify opacity changes (marked as done)
   - Click again to unmark

4. **Statistics**
   - Verify all stat cards display values
   - Check current usage: 2.4 kW
   - Verify monthly usage: 1,245 kWh

---

### 3. Home Automation (`/automation/`)

**Test Cases:**
1. **Toggle Switches**
   - Click toggle on any automation rule
   - Verify it becomes active/inactive
   - Check notification confirms action

2. **Tab Filtering**
   - Click "Active" tab
   - Verify only active rules show
   - Click "Inactive" to see disabled rules
   - Click "All" to reset

3. **Rule Management**
   - Click "Edit" button
   - Verify notification appears
   - Click "Delete" on any rule
   - Confirm deletion in dialog
   - Verify rule is removed

4. **Rule Details**
   - Verify each rule shows trigger info
   - Check action count displays
   - Verify last run time shows

---

### 4. AI Assistant (`/ai/`)

**Test Cases:**
1. **Send Message**
   - Type "Turn on lights" in input
   - Press Enter or click send button
   - Verify message appears in chat
   - Check AI response appears below

2. **Quick Actions**
   - Click "Turn on lights" quick action
   - Verify message is sent automatically
   - Check AI response

3. **Message History**
   - Send multiple messages
   - Verify all messages display
   - Check timestamps show "Just now"

4. **Auto-scroll**
   - Send several messages
   - Verify chat scrolls to latest message
   - Check no manual scrolling needed

---

### 5. Architecture Design (`/architecture/`)

**Test Cases:**
1. **Tab Navigation**
   - Click "My Projects" tab
   - Verify notification shows
   - Try "Templates", "Shared", "Archived"

2. **Project Cards**
   - Click on any project card
   - Verify notification shows project name
   - Check all project info displays

3. **Project Actions**
   - Click "Edit" on a project
   - Verify notification appears
   - Click "Delete" and confirm
   - Verify project is removed

4. **Feature Cards**
   - Hover over feature cards
   - Verify cards move up slightly
   - Check all 6 features display

---

### 6. Professional Consultation (`/consultation/`)

**Test Cases:**
1. **Tab Navigation**
   - Click "Experts" tab
   - Verify experts display
   - Try "My Bookings" and "Services"

2. **Expert Profiles**
   - Verify all 6 experts display
   - Check ratings show (★★★★★)
   - Verify stats display (Projects, Satisfaction)

3. **Booking Modal**
   - Click "Book" on any expert
   - Verify modal appears
   - Fill in date, time, message
   - Click "Confirm Booking"
   - Verify success notification

4. **Services**
   - Click on any service card
   - Verify notification shows service name
   - Check pricing displays correctly

---

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Pages not loading | Ensure server is running on port 8001 |
| Login required | Create account or login first |
| Notifications not showing | Check browser console for errors |
| Buttons not responding | Refresh page and try again |
| Mobile layout broken | Check viewport meta tag in HTML |

---

## Performance Checklist

- ✅ Pages load in < 2 seconds
- ✅ Animations are smooth (60fps)
- ✅ No console errors
- ✅ Responsive on mobile (375px+)
- ✅ All buttons are clickable
- ✅ Notifications appear/disappear correctly

---

## Browser Compatibility

Tested and working on:
- ✅ Chrome/Chromium
- ✅ Firefox
- ✅ Safari
- ✅ Edge

---

## Notes

- All features require user to be logged in
- Notifications auto-dismiss after 3 seconds
- Modal dialogs can be closed by clicking outside
- Search is case-insensitive
- All data is simulated (not persisted to database)

---

**Last Updated**: 2024
**Status**: All features tested and working ✅

