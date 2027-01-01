<#
.SYNOPSIS
  Captures the DCS Model Viewer pointer coordinates as an enlarged, readable picture.
.DESCRIPTION
  Each time the pointer rests over the Model Viewer, saves what it is on (left) and the red
  X/Y/Z readout beside it (right). Only takes screenshots: it never clicks, types or touches
  model files. Windows only. See ../references/model-viewer-measuring.md.
.EXAMPLE
  modelviewer-readout.ps1 -Out "$env:TEMP\panel.png" -Seconds 30
#>
param(
    [Parameter(Mandatory)][string]$Out,
    [ValidateRange(5, 300)][int]$Seconds = 30
)
$ErrorActionPreference = 'Stop'

$Out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Out)
if ([IO.Path]::GetExtension($Out) -ne '.png') { throw "-Out must be a .png file: $Out" }
if (Test-Path -LiteralPath $Out) { throw "File already exists: $Out" }
if (-not (Test-Path -LiteralPath (Split-Path $Out))) { throw "Folder does not exist: $(Split-Path $Out)" }

$viewer = Get-Process ModelViewer2 -ErrorAction SilentlyContinue |
    Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $viewer) { throw 'The Model Viewer (ModelViewer2.exe) is not open.' }

Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing @'
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Runtime.InteropServices;
using System.Threading;

public static class ViewerReadout {
    [StructLayout(LayoutKind.Sequential)] struct Pt { public int X, Y; }
    [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] static extern bool GetCursorPos(out Pt p);
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();

    const int PollMs = 80, RestPolls = 7;   // pointer must be still for about 0.6 s

    static Bitmap Grab(int x, int y, int w, int h) {
        var b = new Bitmap(w, h);
        using (var g = Graphics.FromImage(b)) g.CopyFromScreen(x, y, 0, 0, b.Size);
        return b;
    }

    // Red text becomes dark on white; everything else fades out.
    static void KeepRed(Bitmap b) {
        for (int x = 0; x < b.Width; x++)
            for (int y = 0; y < b.Height; y++) {
                var c = b.GetPixel(x, y);
                int v = 255 - (int)(1.6 * (c.R - Math.Max(c.G, c.B)));
                v = Math.Max(0, Math.Min(255, v));
                b.SetPixel(x, y, Color.FromArgb(v, v, v));
            }
    }

    static Bitmap Row(Pt p, int number) {
        var row = new Bitmap(860, 250);
        using (var under = Grab(p.X - 60, p.Y - 40, 120, 80))
        using (var text = Grab(p.X + 10, p.Y + 8, 90, 52))
        using (var g = Graphics.FromImage(row))
        using (var font = new Font("Arial", 11)) {
            KeepRed(text);
            g.Clear(Color.White);
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.DrawImage(under, 0, 20, 345, 230);
            g.DrawImage(text, 400, 0, 430, 248);
            g.DrawString("#" + number + "  px " + p.X + "," + p.Y, font, Brushes.Blue, 0, 0);
        }
        return row;
    }

    public static int Run(IntPtr viewer, int seconds, string path) {
        SetProcessDPIAware();
        var rows = new List<Bitmap>();
        var last = new Pt();
        int still = 0;
        bool done = true;
        var clock = Stopwatch.StartNew();
        while (clock.Elapsed.TotalSeconds < seconds) {
            Pt p;
            GetCursorPos(out p);
            if (p.X != last.X || p.Y != last.Y) { last = p; still = 0; done = false; }
            else still++;
            if (!done && still >= RestPolls && GetForegroundWindow() == viewer) {
                done = true;
                rows.Add(Row(p, rows.Count + 1));
            }
            Thread.Sleep(PollMs);
        }
        if (rows.Count == 0) return 0;

        int cols = rows.Count > 5 ? 2 : 1, perCol = (rows.Count + cols - 1) / cols;
        using (var sheet = new Bitmap(870 * cols, 255 * perCol)) {
            using (var g = Graphics.FromImage(sheet)) {
                g.Clear(Color.Gray);
                for (int i = 0; i < rows.Count; i++)
                    g.DrawImage(rows[i], 870 * (i / perCol), 255 * (i % perCol));
            }
            sheet.Save(path);
        }
        foreach (var r in rows) r.Dispose();
        return rows.Count;
    }
}
'@

$count = [ViewerReadout]::Run($viewer.MainWindowHandle, $Seconds, $Out)
if ($count -eq 0) { throw 'No readings captured. Keep the Model Viewer in front and rest the pointer on each point.' }
"$count readings saved to $Out"
