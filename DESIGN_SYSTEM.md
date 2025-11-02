# SafeNest Design System v2.0

## Overview
A comprehensive design system for enterprise-level UI consistency, accessibility, and performance.

---

## 1. COLOR PALETTE

### Primary Brand Colors
```
Cyan:     #00ffff (Primary action, highlights)
Purple:   #8a2be2 (Secondary action, accents)
Dark:     #1a1d3a (Primary background)
Light:    rgba(0, 255, 255, 0.1) (Subtle highlights)
```

### Semantic Colors
```
Success:  #10b981 (Confirmations, positive actions)
Danger:   #ef4444 (Errors, destructive actions)
Warning:  #f59e0b (Warnings, cautions)
Accent:   #00ff88 (Highlights, emphasis)
```

### Neutral Palette (Gray Scale)
```
50:   #f8fafc (Lightest)
100:  #f1f5f9
200:  #e2e8f0
300:  #cbd5e1
400:  #94a3b8
500:  #64748b
600:  #475569
700:  #334155
800:  #1e293b
900:  #0f172a (Darkest)
```

---

## 2. TYPOGRAPHY

### Font Family
- **Primary**: Inter (system fallback: -apple-system, BlinkMacSystemFont, Segoe UI, Roboto)
- **Monospace**: Fira Code (for code blocks)

### Font Sizes
```
xs:   0.75rem   (12px)
sm:   0.875rem  (14px)
base: 1rem      (16px)
lg:   1.125rem  (18px)
xl:   1.25rem   (20px)
2xl:  1.5rem    (24px)
3xl:  1.875rem  (30px)
4xl:  2.25rem   (36px)
5xl:  3rem      (48px)
```

### Font Weights
```
Light:      300
Normal:     400
Medium:     500
Semibold:   600
Bold:       700
Extrabold:  800
```

### Line Heights
```
Tight:    1.2
Normal:   1.5
Relaxed:  1.75
Loose:    2
```

---

## 3. SPACING SYSTEM (8px Grid)

```
xs:   0.25rem  (2px)
sm:   0.5rem   (4px)
md:   1rem     (8px)
lg:   1.5rem   (12px)
xl:   2rem     (16px)
2xl:  3rem     (24px)
3xl:  4rem     (32px)
```

---

## 4. BORDER RADIUS

```
sm:   0.375rem (3px)
md:   0.5rem   (4px)
lg:   0.75rem  (6px)
xl:   1rem     (8px)
2xl:  1.5rem   (12px)
full: 9999px   (Pill-shaped)
```

---

## 5. SHADOWS

```
sm:   0 1px 2px 0 rgba(0, 0, 0, 0.05)
md:   0 4px 6px -1px rgba(0, 0, 0, 0.1)
lg:   0 10px 15px -3px rgba(0, 0, 0, 0.1)
xl:   0 20px 25px -5px rgba(0, 0, 0, 0.1)
glow: 0 0 20px rgba(0, 255, 255, 0.3)
```

---

## 6. TRANSITIONS

```
fast:   150ms ease
normal: 300ms ease
slow:   500ms ease
```

---

## 7. COMPONENT LIBRARY

### Buttons
- **Primary**: Cyan background, full width on mobile
- **Secondary**: Purple background
- **Tertiary**: Ghost style with border
- **Danger**: Red background for destructive actions
- **Disabled**: Reduced opacity, no pointer events

### Forms
- **Input**: 44px minimum height (touch-friendly)
- **Label**: Always visible, semantic HTML
- **Error State**: Red border + error message
- **Focus State**: Cyan outline, 2px offset
- **Placeholder**: Gray-500 color

### Cards
- **Base**: Glass effect with backdrop blur
- **Hover**: Slight scale and shadow increase
- **Border**: Cyan with 0.2 opacity
- **Padding**: 1.5rem (lg spacing)

### Navigation
- **Primary Nav**: Horizontal on desktop, hamburger on mobile
- **Active State**: Cyan underline or background
- **Focus**: Visible outline for keyboard users
- **Mobile**: Full-screen overlay menu

### Modals
- **Overlay**: Semi-transparent with blur
- **Content**: Glass effect, max-width 500px
- **Close Button**: Top-right, 35x35px minimum
- **Animation**: Scale from 0.8 to 1

### Notifications
- **Toast**: Fixed position, auto-dismiss after 5s
- **Types**: Success (green), Error (red), Warning (yellow), Info (blue)
- **Animation**: Slide in from top/bottom

---

## 8. RESPONSIVE BREAKPOINTS

```
Mobile:        320px - 480px
Tablet:        481px - 768px
Desktop:       769px - 1024px
Large Desktop: 1025px+
```

---

## 9. ACCESSIBILITY STANDARDS (WCAG 2.1 AA)

### Color Contrast
- Text: 4.5:1 minimum
- Large text: 3:1 minimum
- UI components: 3:1 minimum

### Touch Targets
- Minimum: 44x44px
- Recommended: 48x48px

### Keyboard Navigation
- Tab order logical and visible
- Focus indicators always visible
- Escape key closes modals/menus

### Semantic HTML
- Use proper heading hierarchy (h1-h6)
- Form inputs with labels
- Buttons for actions, links for navigation
- ARIA labels where needed

---

## 10. DARK/LIGHT THEME

### Dark Theme (Default)
- Background: #0f172a
- Text: #f8fafc
- Borders: rgba(0, 255, 255, 0.2)

### Light Theme
- Background: #f8fafc
- Text: #0f172a
- Borders: rgba(0, 255, 255, 0.3)

---

## 11. IMPLEMENTATION CHECKLIST

- [ ] Create CSS custom properties file
- [ ] Build component library with examples
- [ ] Document all components in Storybook
- [ ] Create accessibility audit checklist
- [ ] Set up automated testing for components
- [ ] Create design tokens JSON export
- [ ] Document usage guidelines
- [ ] Create component templates

---

## 12. USAGE GUIDELINES

### Do's
✅ Use design tokens for consistency
✅ Follow spacing grid (8px)
✅ Maintain color contrast ratios
✅ Test on real devices
✅ Use semantic HTML
✅ Provide keyboard navigation

### Don'ts
❌ Hard-code colors
❌ Use arbitrary spacing values
❌ Ignore accessibility requirements
❌ Create new components without design review
❌ Use non-semantic HTML
❌ Forget focus states

---

## 13. COMPONENT EXAMPLES

### Button Component
```html
<button class="btn btn-primary">
  <i class="fas fa-check"></i> Confirm
</button>
```

### Form Input
```html
<div class="form-group">
  <label for="email">Email Address</label>
  <input type="email" id="email" class="form-input" required>
  <span class="error-message" role="alert"></span>
</div>
```

### Card Component
```html
<div class="card">
  <div class="card-header">
    <h3>Card Title</h3>
  </div>
  <div class="card-body">
    Content here
  </div>
</div>
```

---

## 14. PERFORMANCE CONSIDERATIONS

- Use CSS variables for theming
- Minimize repaints with will-change
- Lazy load images with loading="lazy"
- Use WebP with fallbacks
- Implement critical CSS inline
- Defer non-critical JavaScript

---

## 15. MAINTENANCE & UPDATES

- Review design system quarterly
- Update based on user feedback
- Keep component library current
- Document breaking changes
- Version design system releases

