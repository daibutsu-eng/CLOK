import { NextRequest, NextResponse } from 'next/server';
import { exec } from 'child_process';
import { promisify } from 'util';
import path from 'path';
import fs from 'fs';

const execAsync = promisify(exec);

export async function POST(request: NextRequest) {
    try {
        const { amount } = await request.json();

        if (!amount || amount <= 0) {
            return NextResponse.json({ error: 'Invalid amount' }, { status: 400 });
        }

        // Get settings from environment variables
        const tokenAddress = process.env.MUSD_ADDRESS;
        const systemWallet = process.env.SYSTEM_PROVIDER_WALLET;
        const nfcIdsFile = process.env.NFC_IDS_FILE || '/app/data/nfc_ids.txt';
        const exportDir = '/app/exports';
        const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
        const csvFileName = `payroll_${timestamp}.csv`;
        const csvPath = path.join(exportDir, csvFileName);

        // Create export directory
        if (!fs.existsSync(exportDir)) {
            fs.mkdirSync(exportDir, { recursive: true });
        }

        // Execute export_payroll.py
        const command = [
            'python',
            '/app/src/scripts/export_payroll.py',
            '--token', tokenAddress,
            '--amount', amount.toString(),
            '--system-wallet', systemWallet,
            '--nfc-ids-file', nfcIdsFile,
            '--export-csv', csvPath,
        ].join(' ');

        const { stdout, stderr } = await execAsync(command, {
            cwd: '/app',
            timeout: 60000, // 60sec timeout
        });

        // Check for CSV file existence
        if (!fs.existsSync(csvPath)) {
            throw new Error(`CSV file was not created at ${csvPath}`);
        }

        // Calculate System Fee
        const systemFee = (amount * 0.002).toFixed(4);

        return NextResponse.json({
            success: true,
            message: 'Payroll CSV exported successfully',
            csvFileName,
            downloadUrl: `/api/download/${csvFileName}`,
            systemFee,
            logs: stdout,
        });

    } catch (error: any) {
        console.error('Export error:', error);

        const errorMessage = error.message || '';

        // Catch specific errors from export_payroll.py
        if (errorMessage.includes("NO_POINTS_FOUND") || (error.stderr && error.stderr.includes("NO_POINTS_FOUND"))) {
            return NextResponse.json(
                { error: 'No points found to distribute. Please wait for users to clock out.' },
                { status: 400 }
            );
        }

        return NextResponse.json(
            { error: errorMessage || 'Export failed' },
            { status: 500 }
        );
    }
}
