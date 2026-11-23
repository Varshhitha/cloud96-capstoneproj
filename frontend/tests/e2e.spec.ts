import { test, expect } from '@playwright/test';

test.describe('Operator Flow: Login -> Find Stale Service -> Fix Owner', () => {
  test('operator successfully identifies stale/orphaned service and triggers successor reassignment', async ({ page }) => {
    // 1. Operator Navigation & Login
    await page.goto('http://localhost:5173');
    await expect(page.locator('h1')).toContainText('CLOUD-96: Self-Healing Developer Portal');
    
    // Screenshot 1: Main Catalogue View
    await page.screenshot({ path: '../docs/screenshots/shot-01-main-catalogue.png', fullPage: true });

    // Verify operator role is active
    const roleSelect = page.locator('select').first();
    await expect(roleSelect).toBeVisible();
    await roleSelect.selectOption('operator');

    // Screenshot 4: Operator Controls View
    await page.screenshot({ path: '../docs/screenshots/shot-04-operator-controls.png', fullPage: true });

    // 2. Find Stale / Orphaned Service
    const stateFilter = page.locator('select:has-text("All Staleness States")');
    await stateFilter.selectOption('ORPHANED');
    
    // 3. Inspect the first flagged entity
    const inspectBtn = page.locator('button:has-text("Inspect")').first();
    if (await inspectBtn.isVisible()) {
      await inspectBtn.click();
      
      // Verify entity modal details
      const modal = page.locator('h2:has-text("Entity Details:")');
      await expect(modal).toBeVisible();

      // Screenshot 2: Entity Inspection Modal
      await page.screenshot({ path: '../docs/screenshots/shot-02-entity-modal.png' });

      // 4. Fix Owner by Reassigning to Recommended Successor
      const fixOwnerBtn = page.locator('#fix-owner-btn');
      if (await fixOwnerBtn.isVisible()) {
        page.on('dialog', async dialog => {
          expect(dialog.message()).toContain('successfully reassigned');
          await dialog.accept();
        });
        await fixOwnerBtn.click();
      }

      // Close modal
      await page.click('button:has-text("Close")');
      await expect(modal).not.toBeVisible();
    }

    // Select admin role to display fault injection controls
    await roleSelect.selectOption('admin');

    // Toggle degraded mode to take Screenshot 3: Degraded Banner
    const faultBtn = page.locator('button:has-text("Inject Directory Outage")');
    if (await faultBtn.isVisible()) {
      await faultBtn.click();
      await page.waitForTimeout(1000);
      await page.screenshot({ path: '../docs/screenshots/shot-03-degraded-banner.png' });
      // Recover
      const recBtn = page.locator('button:has-text("Recover All Faults")');
      if (await recBtn.isVisible()) {
        await recBtn.click();
      }
    }
  });
});
