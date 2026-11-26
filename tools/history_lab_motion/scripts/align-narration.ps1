param(
    [Parameter(Mandatory=$true)][string]$WavePath,
    [Parameter(Mandatory=$true)][string]$OutputPath
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
Add-Type -ReferencedAssemblies System.Speech -TypeDefinition @'
using System;
using System.Speech.Recognition;
using System.Collections.Generic;
using System.Threading;
public static class NarrationTiming {
    public static RecognitionResult[] Collect(SpeechRecognitionEngine engine) {
        var rows = new List<RecognitionResult>();
        using (var done = new ManualResetEvent(false)) {
            engine.SpeechRecognized += (s, e) => rows.Add(e.Result);
            engine.RecognizeCompleted += (s, e) => done.Set();
            engine.RecognizeAsync(RecognizeMode.Multiple);
            if (!done.WaitOne(TimeSpan.FromSeconds(90))) {
                engine.RecognizeAsyncCancel();
                throw new TimeoutException("Offline timing exceeded its 90-second bound");
            }
        }
        return rows.ToArray();
    }
}
'@
$scriptPath = Join-Path $PSScriptRoot '../src/cinematic/narration-script.json'
$script = Get-Content -Raw -Encoding UTF8 -LiteralPath $scriptPath | ConvertFrom-Json
function Normalize-Narration([string]$text) {
    return (($text.Replace('ILOVEYOU', 'I love you').Replace('2000', 'two thousand').Replace('U.S.', 'U S').Replace('QR', 'Q R') -replace '[^a-zA-Z0-9'' ]', ' ') -replace '\s+', ' ').Trim().ToLowerInvariant()
}
$phrases = @($script.scenes | ForEach-Object { $_ | ForEach-Object { Normalize-Narration $_ } })
$engine = New-Object System.Speech.Recognition.SpeechRecognitionEngine([System.Globalization.CultureInfo]::GetCultureInfo('en-US'))
try {
    $choices = New-Object System.Speech.Recognition.Choices
    foreach ($phrase in ($phrases | Select-Object -Unique)) { $choices.Add($phrase) }
    $builder = New-Object System.Speech.Recognition.GrammarBuilder
    $builder.Culture = [System.Globalization.CultureInfo]::GetCultureInfo('en-US')
    $builder.Append($choices)
    $engine.LoadGrammar((New-Object System.Speech.Recognition.Grammar($builder)))
    $engine.InitialSilenceTimeout = [TimeSpan]::FromSeconds(10)
    $engine.EndSilenceTimeout = [TimeSpan]::FromMilliseconds(150)
    $engine.EndSilenceTimeoutAmbiguous = [TimeSpan]::FromMilliseconds(300)
    $engine.SetInputToWaveFile((Resolve-Path -LiteralPath $WavePath).Path)
    $results = [System.Collections.Generic.List[object]]::new()
    foreach ($result in [NarrationTiming]::Collect($engine)) {
        $offset = $result.Audio.AudioPosition.TotalSeconds
        $words = @($result.Words | ForEach-Object {
            $wordAudio = $result.GetAudioForWordRange($_, $_)
            [pscustomobject]@{ word=$_.Text; start=$offset + $wordAudio.AudioPosition.TotalSeconds; end=$offset + $wordAudio.AudioPosition.TotalSeconds + $wordAudio.Duration.TotalSeconds; confidence=$_.Confidence }
        })
        $results.Add([pscustomobject]@{text=$result.Text; start=$offset; end=$offset + $result.Audio.Duration.TotalSeconds; confidence=$result.Confidence; words=$words})
    }
    [pscustomobject]@{
        method='Windows offline constrained grammar timing aid; not caption authorship or human listening verification'
        engine=$engine.RecognizerInfo.Id
        phrases=$results
    } | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $OutputPath -Encoding UTF8
    Write-Output ('Matched phrase candidates: ' + $results.Count + ' / ' + $phrases.Count)
} finally { $engine.Dispose() }
