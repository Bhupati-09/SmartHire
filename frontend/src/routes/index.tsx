import { useEffect, useRef, useState, type ChangeEvent, type DragEvent, type FormEvent } from "react";
import {
  Activity,
  ArrowLeft,
  ArrowRight,
  BadgeCheck,
  BriefcaseBusiness,
  Check,
  CheckCircle2,
  CircleAlert,
  FileCheck2,
  FileText,
  FileUp,
  GraduationCap,
  LoaderCircle,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Target,
  Trash2,
} from "lucide-react";
import {
  analyzeFiles,
  analyzeText,
  checkBackendHealth,
  getApiBaseUrl,
  type AnalysisResult,
} from "../api";
import {
  ACCEPTED_FILE_TYPES,
  extractText,
  getFileError,
  MAX_FILE_BYTES,
  MAX_TEXT_LENGTH,
} from "../file-text";

type BackendState = "checking" | "online" | "offline";
type FileSlot = "resume" | "jobDescription";

const loadingMessages = [
  "Reviewing the resume and role",
  "Checking evidence against requirements",
  "Preparing the model result",
];

const apiBaseUrl = getApiBaseUrl();

export function SmartHire() {
  const resumeInputRef = useRef<HTMLInputElement>(null);
  const jobInputRef = useRef<HTMLInputElement>(null);
  const [resumeText, setResumeText] = useState("");
  const [jobDescriptionText, setJobDescriptionText] = useState("");
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [jobDescriptionFile, setJobDescriptionFile] = useState<File | null>(null);
  const [fileError, setFileError] = useState<string | null>(null);
  const [analysisError, setAnalysisError] = useState<string | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [loadingStep, setLoadingStep] = useState(0);
  const [backendState, setBackendState] = useState<BackendState>("checking");
  const [result, setResult] = useState<AnalysisResult | null>(null);

  async function refreshBackendStatus(signal?: AbortSignal) {
    setBackendState("checking");
    try {
      await checkBackendHealth(signal);
      setBackendState("online");
    } catch {
      if (!signal?.aborted) setBackendState("offline");
    }
  }

  useEffect(() => {
    const controller = new AbortController();
    void refreshBackendStatus(controller.signal);
    return () => controller.abort();
  }, []);

  useEffect(() => {
    if (!isAnalyzing) return;
    const timer = window.setInterval(() => {
      setLoadingStep((current) => Math.min(current + 1, loadingMessages.length - 1));
    }, 1_800);
    return () => window.clearInterval(timer);
  }, [isAnalyzing]);

  function setFile(slot: FileSlot, file: File | null) {
    if (!file) return;
    const error = getFileError(file);
    if (error) {
      setFileError(error);
      if (slot === "resume") setResumeFile(null);
      else setJobDescriptionFile(null);
      return;
    }
    setFileError(null);
    setAnalysisError(null);
    if (slot === "resume") setResumeFile(file);
    else setJobDescriptionFile(file);
  }

  function handleFileChange(slot: FileSlot, event: ChangeEvent<HTMLInputElement>) {
    setFile(slot, event.currentTarget.files?.item(0) ?? null);
    event.currentTarget.value = "";
  }

  function handleDrop(slot: FileSlot, event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setFile(slot, event.dataTransfer.files.item(0));
  }

  function clearFile(slot: FileSlot) {
    setFileError(null);
    if (slot === "resume") setResumeFile(null);
    else setJobDescriptionFile(null);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (isAnalyzing) return;

    const resumeInput = resumeText.trim();
    const jobInput = jobDescriptionText.trim();
    if (!resumeInput && !resumeFile) {
      setAnalysisError("Add resume text or choose a resume file.");
      return;
    }
    if (!jobInput && !jobDescriptionFile) {
      setAnalysisError("Add job description text or choose a job description file.");
      return;
    }
    if (resumeInput.length > MAX_TEXT_LENGTH || jobInput.length > MAX_TEXT_LENGTH) {
      setAnalysisError(`Pasted text must be ${MAX_TEXT_LENGTH.toLocaleString()} characters or fewer per field.`);
      return;
    }
    if (resumeFile && getFileError(resumeFile)) {
      setFileError(getFileError(resumeFile));
      return;
    }
    if (jobDescriptionFile && getFileError(jobDescriptionFile)) {
      setFileError(getFileError(jobDescriptionFile));
      return;
    }

    setAnalysisError(null);
    setResult(null);
    setIsAnalyzing(true);
    setLoadingStep(0);

    try {
      if (resumeFile && jobDescriptionFile && !resumeInput && !jobInput) {
        setResult(await analyzeFiles(resumeFile, jobDescriptionFile));
      } else {
        const [resolvedResume, resolvedJobDescription] = await Promise.all([
          resumeInput || (resumeFile ? extractText(resumeFile) : ""),
          jobInput || (jobDescriptionFile ? extractText(jobDescriptionFile) : ""),
        ]);
        if (!resolvedResume.trim() || !resolvedJobDescription.trim()) {
          throw new Error("Both resume and job description must contain readable text.");
        }
        if (resolvedResume.length > MAX_TEXT_LENGTH || resolvedJobDescription.length > MAX_TEXT_LENGTH) {
          throw new Error(`Extracted text must be ${MAX_TEXT_LENGTH.toLocaleString()} characters or fewer per field.`);
        }
        setResult(await analyzeText(resolvedResume, resolvedJobDescription));
      }
      await refreshBackendStatus();
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (error) {
      setAnalysisError(
        error instanceof Error ? error.message : "Analysis failed. Your inputs are still here; please retry.",
      );
    } finally {
      setIsAnalyzing(false);
    }
  }

  function startOver() {
    setResult(null);
    setAnalysisError(null);
    setFileError(null);
    setResumeText("");
    setJobDescriptionText("");
    setResumeFile(null);
    setJobDescriptionFile(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  const hasResume = Boolean(resumeText.trim() || resumeFile);
  const hasJobDescription = Boolean(jobDescriptionText.trim() || jobDescriptionFile);

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="SmartHire home">
          <span className="brand-mark"><FileCheck2 size={21} aria-hidden="true" /></span>
          <span className="brand-name">SmartHire</span>
        </a>
        <div className="topbar-right">
          <span className="tagline">Intelligent Candidate Screening Powered by Machine Learning</span>
          <button
            type="button"
            className={`backend-pill backend-${backendState}`}
            onClick={() => void refreshBackendStatus()}
            aria-label={`Backend ${backendState}; click to check again`}
          >
            <span className="status-dot" />
            {backendState === "checking" ? "Checking API" : backendState === "online" ? "API connected" : "API offline"}
            <RefreshCw size={13} aria-hidden="true" />
          </button>
        </div>
      </header>

      {!result ? (
        <section className="workspace">
          <div className="hero">
            <div className="eyebrow"><Sparkles size={14} /> RESUME-TO-ROLE ANALYSIS</div>
            <h1>Make the match <span>measurable.</span></h1>
            <p>
              Compare candidate evidence with the role requirements. SmartHire checks each requirement
              and sends your inputs to the configured Python prediction service.
            </p>
          </div>

          <form onSubmit={handleSubmit}>
            <div className="input-grid">
              <InputCard
                title="Candidate resume"
                subtitle="Paste text, upload a document, or combine both"
                icon={<FileText size={18} />}
                inputRef={resumeInputRef}
                file={resumeFile}
                text={resumeText}
                slot="resume"
                disabled={isAnalyzing}
                onTextChange={(value) => {
                  setResumeText(value);
                  setAnalysisError(null);
                }}
                onFileChange={handleFileChange}
                onDrop={handleDrop}
                onBrowse={() => resumeInputRef.current?.click()}
                onRemove={clearFile}
              />
              <InputCard
                title="Job description"
                subtitle="Paste the role details or upload the description"
                icon={<BriefcaseBusiness size={18} />}
                inputRef={jobInputRef}
                file={jobDescriptionFile}
                text={jobDescriptionText}
                slot="jobDescription"
                disabled={isAnalyzing}
                onTextChange={(value) => {
                  setJobDescriptionText(value);
                  setAnalysisError(null);
                }}
                onFileChange={handleFileChange}
                onDrop={handleDrop}
                onBrowse={() => jobInputRef.current?.click()}
                onRemove={clearFile}
              />
            </div>

            {fileError && (
              <div className="alert alert-error" role="alert">
                <CircleAlert size={17} /> {fileError}
              </div>
            )}

            <div className="submit-row">
              <div className="input-hint">
                <ShieldCheck size={16} />
                <span>PDF, DOCX, TXT · Up to {MAX_FILE_BYTES / (1024 * 1024)} MB per file</span>
              </div>
              <button
                className="primary-button"
                type="submit"
                disabled={!hasResume || !hasJobDescription || isAnalyzing}
              >
                {isAnalyzing ? <LoaderCircle className="spin" size={18} /> : <Target size={18} />}
                {isAnalyzing ? "Analyzing…" : "Analyze candidate"}
                {!isAnalyzing && <ArrowRight size={17} />}
              </button>
            </div>

            {isAnalyzing && (
              <div className="loading-panel" role="status" aria-live="polite">
                <LoaderCircle className="spin" size={20} />
                <div>
                  <strong>{loadingMessages[loadingStep]}</strong>
                  <span>The actual prediction is being computed by the SmartHire backend.</span>
                </div>
              </div>
            )}

            {analysisError && (
              <div className="alert alert-error analysis-alert" role="alert">
                <CircleAlert size={17} />
                <span>{analysisError}</span>
                <button className="text-button" type="submit" disabled={isAnalyzing}>
                  Retry <ArrowRight size={14} />
                </button>
              </div>
            )}
          </form>

          <div className="disclosure">
            <ShieldCheck size={17} />
            <p>
              SmartHire is a decision-support prototype, not an automated hiring decision-maker.
              Review every result. Inputs are sent to the configured backend; data handling depends
              on that backend and its deployment.
            </p>
          </div>
        </section>
      ) : (
        <Results result={result} onStartOver={startOver} />
      )}

      <footer className="footer">
        <span>SmartHire</span><i>·</i>
        <span>Evidence-led candidate screening</span><i>·</i>
        <span>Model scores are ranking indicators, not hiring probabilities</span>
      </footer>
    </main>
  );
}

interface InputCardProps {
  title: string;
  subtitle: string;
  icon: React.ReactNode;
  inputRef: React.RefObject<HTMLInputElement | null>;
  file: File | null;
  text: string;
  slot: FileSlot;
  disabled: boolean;
  onTextChange: (value: string) => void;
  onFileChange: (slot: FileSlot, event: ChangeEvent<HTMLInputElement>) => void;
  onDrop: (slot: FileSlot, event: DragEvent<HTMLDivElement>) => void;
  onBrowse: () => void;
  onRemove: (slot: FileSlot) => void;
}

function InputCard({
  title,
  subtitle,
  icon,
  inputRef,
  file,
  text,
  slot,
  disabled,
  onTextChange,
  onFileChange,
  onDrop,
  onBrowse,
  onRemove,
}: InputCardProps) {
  const [dragging, setDragging] = useState(false);
  const maxLength = MAX_TEXT_LENGTH;
  return (
    <section className="input-card">
      <div className="card-heading">
        <span className={`card-icon ${slot === "resume" ? "icon-violet" : "icon-teal"}`}>{icon}</span>
        <div>
          <h2>{title}</h2>
          <p>{subtitle}</p>
        </div>
      </div>

      <div
        className={`drop-zone ${dragging ? "drop-zone-active" : ""} ${file ? "drop-zone-file" : ""}`}
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(event) => {
          setDragging(false);
          onDrop(slot, event);
        }}
      >
        <input
          ref={inputRef}
          type="file"
          accept={ACCEPTED_FILE_TYPES}
          className="visually-hidden"
          aria-label={`Choose ${title.toLowerCase()} file`}
          onChange={(event) => onFileChange(slot, event)}
        />
        {file ? (
          <div className="selected-file">
            <span className="file-icon"><FileCheck2 size={18} /></span>
            <div className="file-details">
              <strong title={file.name}>{file.name}</strong>
              <span>{formatBytes(file.size)} · {text.trim() ? "Pasted text takes priority" : "Ready to upload"}</span>
            </div>
            <button type="button" className="icon-button" onClick={() => onRemove(slot)} disabled={disabled} aria-label={`Remove ${file.name}`}>
              <Trash2 size={16} />
            </button>
          </div>
        ) : (
          <>
            <span className="upload-icon"><FileUp size={20} /></span>
            <strong>Drop a file here</strong>
            <span className="muted-copy">or</span>
            <button type="button" className="browse-button" onClick={onBrowse} disabled={disabled}>
              Browse files
            </button>
          </>
        )}
      </div>

      <div className="divider"><span>OR PASTE TEXT</span></div>
      <textarea
        value={text}
        onChange={(event) => onTextChange(event.currentTarget.value)}
        disabled={disabled}
        maxLength={maxLength}
        placeholder={slot === "resume" ? "Paste the candidate's resume text…" : "Paste the job description…"}
        aria-label={`${title} text`}
      />
      <div className="field-footer">
        <span>{text.length.toLocaleString()} / {maxLength.toLocaleString()} characters</span>
        {text.trim() && file && <span className="precedence-note">Pasted text is used instead of the file</span>}
      </div>
    </section>
  );
}

function Results({ result, onStartOver }: { result: AnalysisResult; onStartOver: () => void }) {
  const probabilityRows = [
    { key: "good_match", label: "Good Match", value: result.probabilities.good_match, tone: "good" },
    { key: "potential_match", label: "Potential Match", value: result.probabilities.potential_match, tone: "potential" },
    { key: "poor_match", label: "Poor Match", value: result.probabilities.poor_match, tone: "poor" },
  ];

  return (
    <section className="results">
      <div className="results-header">
        <button type="button" className="back-button" onClick={onStartOver}>
          <ArrowLeft size={16} /> New analysis
        </button>
        <div className="eyebrow"><Activity size={14} /> BACKEND ANALYSIS COMPLETE</div>
        <h1>Candidate <span>evaluation</span></h1>
        <p>Generated by {result.model_name}. Review the evidence and requirements below.</p>
      </div>

      <div className="score-grid">
        <ScoreCard label="Overall Match Score" value={`${formatNumber(result.score)}%`} icon={<Target size={19} />} detail="Ranking index" />
        <ScoreCard label="Candidate Suitability" value={result.suitability} icon={<BadgeCheck size={19} />} detail="Predicted class" />
        <ScoreCard
          label="Model Prediction Probability"
          value={`${formatPercent(result.top_class_probability)}%`}
          icon={<Activity size={19} />}
          detail="Top-class probability · not calibrated"
        />
      </div>

      <section className="result-panel">
        <PanelHeading icon={<Activity size={18} />} title="Prediction breakdown" aside={`Model: ${result.model_name}`} />
        <div className="probability-list">
          {probabilityRows.map((item) => (
            <div className="probability-row" key={item.key}>
              <div className="probability-label"><span className={`legend-dot ${item.tone}`} />{item.label}</div>
              <div className="probability-track"><span className={`probability-fill ${item.tone}`} style={{ width: `${clampProbability(item.value)}%` }} /></div>
              <strong>{formatPercent(item.value)}%</strong>
            </div>
          ))}
        </div>
      </section>

      <section className="result-panel">
        <PanelHeading icon={<CheckCircle2 size={18} />} title="Skills analysis" />
        <div className="skills-grid">
          <SkillList title="Demonstrated Skills" values={result.matched_skills} tone="green" />
          <SkillList title="Mentioned Skills" values={result.mentioned_skills} tone="amber" />
          <SkillList title="Missing Mandatory Requirements" values={result.missing_mandatory} tone="red" />
          <SkillList title="Contradicted Requirements" values={result.contradicted} tone="red" />
        </div>
      </section>

      <div className="assessment-grid">
        <section className="result-panel">
          <PanelHeading icon={<BriefcaseBusiness size={18} />} title="Experience analysis" />
          <div className="assessment-value">
            <strong>{result.experience_years == null ? "Not extracted" : `${formatNumber(result.experience_years)} years`}</strong>
            <span>Extracted experience</span>
          </div>
          <AssessmentStatus status={result.experience_assessment} />
        </section>
        <section className="result-panel">
          <PanelHeading icon={<GraduationCap size={18} />} title="Education analysis" />
          <div className="assessment-value">
            <strong>{result.degree_level == null ? "Not extracted" : `Level ${formatNumber(result.degree_level)}`}</strong>
            <span>Extracted degree level</span>
          </div>
          <AssessmentStatus status={result.degree_assessment} />
        </section>
      </div>

      <section className="result-panel requirements-panel">
        <PanelHeading icon={<FileText size={18} />} title="Detailed requirement analysis" aside={`${result.requirements.length} requirements`} />
        {result.requirements.length ? (
          <div className="table-scroll">
            <table>
              <thead>
                <tr><th>Requirement</th><th>Type</th><th>Importance</th><th>Status</th></tr>
              </thead>
              <tbody>
                {result.requirements.map((requirement, index) => (
                  <tr key={`${requirement.requirement}-${requirement.type}-${index}`}>
                    <td className="requirement-name">{requirement.requirement}</td>
                    <td>{requirement.type}</td>
                    <td><span className={`importance-tag ${requirement.importance.toLowerCase()}`}>{requirement.importance}</span></td>
                    <td><AssessmentStatus status={requirement.status} compact /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="empty-state">The backend did not return detailed requirements for this analysis.</p>
        )}
      </section>

      <div className="result-notice">
        <ShieldCheck size={18} />
        <p>Decision-support only. This score is not a probability of being hired; a human should review every result.</p>
      </div>
      <button type="button" className="primary-button new-analysis" onClick={onStartOver}>
        <RefreshCw size={17} /> Analyze another candidate
      </button>
    </section>
  );
}

function ScoreCard({ label, value, icon, detail }: { label: string; value: string; icon: React.ReactNode; detail: string }) {
  return (
    <article className="score-card">
      <div className="score-card-top"><span>{icon}</span><span className="score-card-label">{label}</span></div>
      <strong className="score-value">{value}</strong>
      <span className="score-detail">{detail}</span>
    </article>
  );
}

function PanelHeading({ icon, title, aside }: { icon: React.ReactNode; title: string; aside?: string }) {
  return (
    <div className="panel-heading">
      <div className="panel-title">{icon}<h2>{title}</h2></div>
      {aside && <span className="panel-aside">{aside}</span>}
    </div>
  );
}

function SkillList({ title, values, tone }: { title: string; values: string[]; tone: string }) {
  return (
    <div className={`skill-list skill-${tone}`}>
      <h3>{title}<span>{values.length}</span></h3>
      {values.length ? (
        <ul>{values.map((value) => <li key={value}><span className="skill-mark">{tone === "green" ? <Check size={12} /> : <span />}</span>{value}</li>)}</ul>
      ) : <p className="empty-state">None identified</p>}
    </div>
  );
}

function AssessmentStatus({ status, compact = false }: { status: string; compact?: boolean }) {
  const normalized = status.toLowerCase();
  const tone = normalized.includes("met") ? "status-good" : normalized.includes("contradict") ? "status-bad" : "status-neutral";
  return (
    <span className={`assessment-status ${tone} ${compact ? "compact" : ""}`}>
      {tone === "status-good" ? <CheckCircle2 size={14} /> : tone === "status-bad" ? <CircleAlert size={14} /> : <span className="neutral-dot" />}
      {status}
    </span>
  );
}

function formatBytes(bytes: number): string {
  return bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB` : `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function formatNumber(value: number): string {
  return Number.isInteger(value) ? String(value) : value.toFixed(1);
}

function formatPercent(value: number): string {
  return (value * 100).toFixed(1);
}

function clampProbability(value: number): number {
  return Number.isFinite(value) ? Math.min(100, Math.max(0, value * 100)) : 0;
}
