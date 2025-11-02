# SafeNest Testing & Quality Assurance Guide

## 1. TESTING FRAMEWORK SETUP

### 1.1 Unit Testing (Jest)

```bash
# Install Jest
npm install --save-dev jest @testing-library/react @testing-library/jest-dom
```

```javascript
// Example: Button component test
import { render, screen } from '@testing-library/react';
import Button from './Button';

describe('Button Component', () => {
  test('renders button with text', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });

  test('calls onClick handler when clicked', () => {
    const handleClick = jest.fn();
    render(<Button onClick={handleClick}>Click</Button>);
    screen.getByText('Click').click();
    expect(handleClick).toHaveBeenCalled();
  });

  test('disables button when disabled prop is true', () => {
    render(<Button disabled>Click</Button>);
    expect(screen.getByText('Click')).toBeDisabled();
  });
});
```

### 1.2 Integration Testing (Cypress)

```bash
# Install Cypress
npm install --save-dev cypress
npx cypress open
```

```javascript
// Example: Login flow test
describe('Login Flow', () => {
  beforeEach(() => {
    cy.visit('https://safenest.com/login');
  });

  it('should login successfully with valid credentials', () => {
    cy.get('input[name="email"]').type('user@example.com');
    cy.get('input[name="password"]').type('password123');
    cy.get('button[type="submit"]').click();
    cy.url().should('include', '/dashboard');
    cy.get('.welcome-message').should('contain', 'Welcome');
  });

  it('should show error with invalid credentials', () => {
    cy.get('input[name="email"]').type('user@example.com');
    cy.get('input[name="password"]').type('wrongpassword');
    cy.get('button[type="submit"]').click();
    cy.get('.error-message').should('contain', 'Invalid credentials');
  });
});
```

### 1.3 Backend Testing (Django)

```python
# tests.py
from django.test import TestCase, Client
from django.contrib.auth.models import User
from devices.models import Device

class DeviceTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.device = Device.objects.create(
            name='Test Device',
            user=self.user,
            type='light'
        )

    def test_device_creation(self):
        self.assertEqual(self.device.name, 'Test Device')
        self.assertEqual(self.device.user, self.user)

    def test_device_list_api(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get('/api/devices/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_device_update(self):
        self.device.name = 'Updated Device'
        self.device.save()
        self.assertEqual(Device.objects.get(id=self.device.id).name, 'Updated Device')
```

---

## 2. PERFORMANCE TESTING

### 2.1 Lighthouse Testing

```bash
# Install Lighthouse CLI
npm install -g @lhci/cli@latest

# Run Lighthouse
lhci autorun
```

```json
// lighthouserc.json
{
  "ci": {
    "collect": {
      "url": ["https://safenest.com"],
      "numberOfRuns": 3,
      "settings": {
        "chromeFlags": "--no-sandbox"
      }
    },
    "assert": {
      "preset": "lighthouse:recommended",
      "assertions": {
        "categories:performance": ["error", {"minScore": 0.9}],
        "categories:accessibility": ["error", {"minScore": 0.9}],
        "categories:best-practices": ["error", {"minScore": 0.9}],
        "categories:seo": ["error", {"minScore": 0.9}]
      }
    },
    "upload": {
      "target": "temporary-public-storage"
    }
  }
}
```

### 2.2 Load Testing (Apache JMeter)

```xml
<!-- test-plan.jmx -->
<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2">
  <hashTree>
    <TestPlan guiclass="TestPlanGui" testclass="TestPlan">
      <elementProp name="TestPlan.user_defined_variables" elementType="Arguments"/>
      <stringProp name="TestPlan.name">SafeNest Load Test</stringProp>
    </TestPlan>
    <hashTree>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup">
        <stringProp name="ThreadGroup.num_threads">100</stringProp>
        <stringProp name="ThreadGroup.ramp_time">60</stringProp>
      </ThreadGroup>
    </hashTree>
  </hashTree>
</jmeterTestPlan>
```

---

## 3. ACCESSIBILITY TESTING

### 3.1 Automated Accessibility Testing

```bash
# Install axe DevTools
npm install --save-dev @axe-core/react

# Install WAVE
npm install --save-dev wave-api
```

```javascript
// Accessibility test
import { axe, toHaveNoViolations } from 'jest-axe';
import { render } from '@testing-library/react';
import App from './App';

expect.extend(toHaveNoViolations);

test('should not have accessibility violations', async () => {
  const { container } = render(<App />);
  const results = await axe(container);
  expect(results).toHaveNoViolations();
});
```

### 3.2 Manual Accessibility Testing

```
Checklist:
- [ ] Keyboard navigation works
- [ ] Screen reader compatible
- [ ] Color contrast adequate
- [ ] Focus indicators visible
- [ ] Form labels present
- [ ] Error messages clear
- [ ] Images have alt text
- [ ] Videos have captions
```

---

## 4. SECURITY TESTING

### 4.1 OWASP Testing

```bash
# Install OWASP ZAP
# Download from: https://www.zaproxy.org/

# Run security scan
zaproxy -cmd -quickurl https://safenest.com -quickout report.html
```

### 4.2 Dependency Vulnerability Scanning

```bash
# Check for vulnerabilities
npm audit
pip install safety
safety check

# Fix vulnerabilities
npm audit fix
```

---

## 5. BROWSER COMPATIBILITY TESTING

### 5.1 BrowserStack Testing

```javascript
// browserstack.conf.js
exports.config = {
  user: process.env.BROWSERSTACK_USER,
  key: process.env.BROWSERSTACK_KEY,
  
  capabilities: [
    {
      browserName: 'Chrome',
      browser_version: 'latest',
      os: 'Windows',
      os_version: '10'
    },
    {
      browserName: 'Firefox',
      browser_version: 'latest',
      os: 'Windows',
      os_version: '10'
    },
    {
      browserName: 'Safari',
      browser_version: 'latest',
      os: 'OS X',
      os_version: 'Monterey'
    }
  ]
};
```

---

## 6. MOBILE TESTING

### 6.1 Responsive Testing

```javascript
// Cypress responsive test
describe('Responsive Design', () => {
  const viewports = [
    { width: 320, height: 568 },   // iPhone SE
    { width: 375, height: 667 },   // iPhone 8
    { width: 768, height: 1024 },  // iPad
    { width: 1920, height: 1080 }  // Desktop
  ];

  viewports.forEach(viewport => {
    it(`should render correctly at ${viewport.width}x${viewport.height}`, () => {
      cy.viewport(viewport.width, viewport.height);
      cy.visit('https://safenest.com');
      cy.get('body').should('be.visible');
    });
  });
});
```

---

## 7. REGRESSION TESTING

### 7.1 Automated Regression Suite

```javascript
// regression-tests.js
describe('Regression Tests', () => {
  it('should maintain existing functionality', () => {
    // Test critical user flows
    cy.visit('https://safenest.com');
    cy.get('.nav-link').first().click();
    cy.url().should('not.equal', 'https://safenest.com');
  });

  it('should not break existing APIs', () => {
    cy.request('GET', '/api/devices/').then(response => {
      expect(response.status).to.equal(200);
      expect(response.body).to.have.property('results');
    });
  });
});
```

---

## 8. QA CHECKLIST

### Pre-Release
- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] Lighthouse score > 90
- [ ] No accessibility violations
- [ ] No security vulnerabilities
- [ ] Cross-browser compatibility verified
- [ ] Mobile responsiveness tested
- [ ] Performance benchmarks met
- [ ] Load testing passed
- [ ] Regression tests passed

### Post-Release
- [ ] Monitor error rates
- [ ] Check user feedback
- [ ] Monitor performance metrics
- [ ] Check security logs
- [ ] Verify analytics tracking
- [ ] Monitor uptime

---

## 9. TESTING TOOLS

- Jest (Unit Testing)
- Cypress (E2E Testing)
- Django TestCase (Backend)
- Lighthouse (Performance)
- axe DevTools (Accessibility)
- OWASP ZAP (Security)
- BrowserStack (Cross-browser)
- Apache JMeter (Load Testing)

---

## 10. CI/CD PIPELINE

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Run unit tests
      run: npm test
    
    - name: Run integration tests
      run: npm run test:e2e
    
    - name: Run Lighthouse
      run: npm run lighthouse
    
    - name: Run accessibility tests
      run: npm run test:a11y
    
    - name: Run security scan
      run: npm audit
```

