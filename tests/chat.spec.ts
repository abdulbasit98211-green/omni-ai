import { test, expect } from '@playwright/test';

test.describe('OmniAI Chat Smoke Test', () => {
  test('should register, login, and send a message', async ({ page }) => {
    // Generate a unique email to avoid collisions on repeated test runs
    const testEmail = `user-${Date.now()}@example.com`;
    const testPassword = 'SecurePassword123';

    // 1. Navigate to the login page (middleware will redirect from '/' to '/login')
    await page.goto('/login');
    await expect(page).toHaveURL(/.*login/);

    // 2. Switch to the "Sign Up" tab
    await page.getByRole('button', { name: 'Sign Up', exact: true }).click();

    // 3. Fill in registration details
    await page.getByPlaceholder('you@example.com').fill(testEmail);
    // There are two password fields: Password and Confirm Password.
    // Let's locate them by their order or using placeholder/labels.
    const passwordInputs = page.locator('input[type="password"]');
    await passwordInputs.nth(0).fill(testPassword);
    await passwordInputs.nth(1).fill(testPassword);

    // 4. Submit registration
    await page.getByRole('button', { name: 'Create Account' }).click();

    // 5. Registration should succeed, auto-sign in, and redirect to Home page
    await expect(page).toHaveURL('/', { timeout: 15000 });

    // 6. Mock the /api/chat and /api/history routes at browser level
    // to avoid hitting the actual LLM API or backend DB for the chat response
    await page.route('**/api/chat', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'text/event-stream',
        body: 'data: {"content": "Hello! I am a mocked AI assistant response."}\n\n',
      });
    });

    await page.route('**/api/history', async (route) => {
      if (route.request().method() === 'POST') {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({ status: 'saved' }),
        });
      } else {
        await route.fallback();
      }
    });

    // 7. Verify the Chat Input is visible
    const chatInput = page.getByPlaceholder('Ask anything...');
    await expect(chatInput).toBeVisible();

    // 8. Type a message and send it
    await chatInput.fill('Hi, this is a test message!');
    await chatInput.press('Enter');

    // 9. Verify the message is added to the UI and the mock response is received
    await expect(page.locator('text=Hi, this is a test message!')).toBeVisible();
    await expect(page.locator('text=Hello! I am a mocked AI assistant response.')).toBeVisible();
  });
});
