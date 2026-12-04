package com.pigeonai.recruitment.service;

import com.pigeonai.recruitment.exception.InvalidResumeException;
import com.pigeonai.recruitment.model.CandidateProfile;
import java.io.IOException;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.text.PDFTextStripper;
import org.springframework.stereotype.Service;

/**
 * Parses PDF resumes and extracts structured candidate skills, qualifications,
 * experience, and certifications.
 */
@Service
public class CandidateExtractionService {

    private static final Pattern EMAIL_PATTERN = Pattern.compile("[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}");
    private static final Pattern PHONE_PATTERN = Pattern.compile("(?:\\+?\\d{1,3}[\\s.-]?)?(?:\\(?\\d{3,5}\\)?[\\s.-]?)?\\d{3,5}[\\s.-]?\\d{4,5}");
    private static final Pattern EXPLICIT_YEARS_PATTERN = Pattern.compile("(\\d+(?:\\.\\d+)?)\\s*\\+?\\s*(?:years?|yrs?)", Pattern.CASE_INSENSITIVE);
    private static final Pattern MONTHS_PATTERN = Pattern.compile("(\\d+)\\s*(?:months?|mos?)\\b", Pattern.CASE_INSENSITIVE);
    private static final Pattern YEAR_RANGE_PATTERN = Pattern.compile("\\b(19\\d{2}|20\\d{2})\\s*[-–—]+\\s*(19\\d{2}|20\\d{2}|present|current|now)\\b", Pattern.CASE_INSENSITIVE);

    private static final List<String> CANONICAL_SKILLS = Collections.unmodifiableList(Arrays.asList(
            "Python", "Java", "C++", "C#", "JavaScript", "TypeScript", "Go", "SQL", "PL/SQL",
            "HTML", "CSS", "Spring Boot", "FastAPI", "Django", "Flask", "React", "Angular",
            "Node.js", ".NET", "ASP.NET", "Machine Learning", "Deep Learning",
            "Artificial Intelligence", "Natural Language Processing", "Computer Vision",
            "Generative AI", "LLM", "RAG", "LangChain", "LangGraph", "PyTorch", "TensorFlow",
            "Scikit-learn", "OpenCV", "Pandas", "NumPy", "Data Analysis", "Statistics",
            "MySQL", "PostgreSQL", "MongoDB", "SQLite", "Oracle", "ChromaDB", "Streamlit",
            "AWS", "Azure", "Google Cloud", "Docker", "Kubernetes", "Jenkins", "SonarQube",
            "Maven", "JUnit", "Artifactory", "Git", "GitHub", "Linux", "REST API",
            "Microservices", "Data Structures & Algorithms", "DBMS", "CI/CD"
    ));

    private static final Map<String, String> SKILL_ALIASES = buildAliases();
    private static final Set<String> NON_NAME_WORDS = new LinkedHashSet<>(Arrays.asList(
            "contact", "email", "mobile", "phone", "linkedin", "github", "skills",
            "achievements", "education", "projects", "experience", "summary", "objective",
            "certifications", "certificates", "resume", "cv", "university", "institute",
            "school", "college", "undergraduate", "engineer", "developer", "languages",
            "frameworks", "tools", "platforms", "databases"
    ));
    private static final List<String> DEGREE_KEYWORDS = Arrays.asList(
            "ph.d", "phd", "m.tech", "m.e", "m.sc", "mca", "mba", "master",
            "b.tech", "b.e", "b.sc", "bca", "bachelor", "diploma", "hsc", "sslc", "cgpa"
    );
    private static final List<String> CERT_KEYWORDS = Arrays.asList(
            "certified", "certification", "certificate", "coursera", "udemy", "ibm",
            "aws certified", "oracle certified", "openai academy", "nptel", "scrum"
    );

    private static Map<String, String> buildAliases() {
        Map<String, String> map = new HashMap<>();
        map.put("py", "Python");
        map.put("js", "JavaScript");
        map.put("ts", "TypeScript");
        map.put("cpp", "C++");
        map.put("csharp", "C#");
        map.put("dotnet", ".NET");
        map.put("nodejs", "Node.js");
        map.put("node", "Node.js");
        map.put("postgres", "PostgreSQL");
        map.put("ml", "Machine Learning");
        map.put("dl", "Deep Learning");
        map.put("ai", "Artificial Intelligence");
        map.put("nlp", "Natural Language Processing");
        map.put("cv", "Computer Vision");
        map.put("k8s", "Kubernetes");
        map.put("gcp", "Google Cloud");
        map.put("springboot", "Spring Boot");
        map.put("spring", "Spring Boot");
        map.put("ci cd", "CI/CD");
        map.put("cicd", "CI/CD");
        map.put("dsa", "Data Structures & Algorithms");
        return Collections.unmodifiableMap(map);
    }

    /**
     * Validate and extract text from PDF bytes using Apache PDFBox.
     */
    public String extractTextFromPdf(byte[] pdfBytes, String filename) {
        if (filename == null || !filename.toLowerCase(Locale.ROOT).endsWith(".pdf")) {
            throw new InvalidResumeException("Only PDF resumes are accepted. Invalid file: " + filename);
        }
        if (pdfBytes == null || pdfBytes.length == 0) {
            throw new InvalidResumeException("Uploaded PDF file is empty: " + filename);
        }
        try (PDDocument document = PDDocument.load(pdfBytes)) {
            PDFTextStripper stripper = new PDFTextStripper();
            String text = stripper.getText(document);
            if (text == null || text.trim().isEmpty()) {
                throw new InvalidResumeException("No readable text found in PDF: " + filename);
            }
            return text;
        } catch (InvalidResumeException ex) {
            throw ex;
        } catch (IOException ex) {
            throw new InvalidResumeException("Failed to parse PDF file '" + filename + "': " + ex.getMessage(), ex);
        }
    }

    /**
     * Extract structured candidate fields from resume text.
     */
    public CandidateProfile extractFromText(String rawText, String filename) {
        if (rawText == null || rawText.trim().isEmpty()) {
            throw new InvalidResumeException("Resume text cannot be empty.");
        }

        List<String> lines = normalizeLines(rawText);
        String joinedText = String.join("\n", lines);
        Map<String, List<String>> sections = splitSections(lines);

        String email = extractEmail(joinedText);
        String phone = extractPhone(lines);
        String name = extractCandidateName(lines, email, filename);
        List<String> skills = extractSkills(sections, joinedText);
        List<String> qualifications = extractQualifications(sections, lines);
        List<String> expLines = sections.getOrDefault("experience", Collections.<String>emptyList());
        List<String> projLines = sections.getOrDefault("projects", Collections.<String>emptyList());
        List<String> experience = extractExperienceItems(expLines, projLines);
        double experienceYears = estimateExperienceYears(expLines, sections.getOrDefault("summary", Collections.<String>emptyList()));
        List<String> certifications = extractCertifications(sections, lines);

        CandidateProfile profile = new CandidateProfile();
        profile.setFilename(filename);
        profile.setCandidateName(name);
        profile.setEmail(email);
        profile.setPhone(phone);
        profile.setSkills(skills);
        profile.setQualifications(qualifications);
        profile.setExperience(experience);
        profile.setExperienceYears(experienceYears);
        profile.setCertifications(certifications);
        profile.setRawText(joinedText);
        profile.setUploadedAt(Instant.now().toString());
        return profile;
    }

    public static String normalizeSkill(String rawSkill) {
        if (rawSkill == null) {
            return "";
        }
        String cleaned = rawSkill.replaceAll("[•▪●]", "").trim();
        if (cleaned.isEmpty()) {
            return "";
        }
        String lower = cleaned.toLowerCase(Locale.ROOT);
        if (SKILL_ALIASES.containsKey(lower)) {
            return SKILL_ALIASES.get(lower);
        }
        for (String canonical : CANONICAL_SKILLS) {
            if (canonical.equalsIgnoreCase(cleaned)) {
                return canonical;
            }
        }
        return cleaned;
    }

    private List<String> normalizeLines(String rawText) {
        List<String> lines = new ArrayList<>();
        for (String rawLine : rawText.split("\\r?\\n")) {
            String cleaned = rawLine.replace("\u200b", "").replace('\u00a0', ' ')
                    .replaceAll("[ \\t]+", " ").trim();
            if (!cleaned.isEmpty()) {
                lines.add(cleaned);
            }
        }
        return lines;
    }

    private Map<String, List<String>> splitSections(List<String> lines) {
        Map<String, List<String>> sections = new LinkedHashMap<>();
        String current = "preamble";
        sections.put(current, new ArrayList<String>());

        for (String line : lines) {
            String header = classifyHeader(line);
            if (header != null) {
                current = header;
                if (!sections.containsKey(current)) {
                    sections.put(current, new ArrayList<String>());
                }
            } else {
                sections.get(current).add(line);
            }
        }
        return sections;
    }

    private String classifyHeader(String line) {
        String normalized = line.replaceAll("^[:|\\-–—•▪●\\s]+|[:|\\-–—•▪●\\s]+$", "").toLowerCase(Locale.ROOT);
        if (normalized.isEmpty() || normalized.length() > 45) {
            return null;
        }
        if (normalized.equals("skills") || normalized.equals("technical skills") || normalized.equals("core skills")) {
            return "skills";
        }
        if (normalized.equals("education") || normalized.equals("qualifications") || normalized.equals("academic qualifications")) {
            return "education";
        }
        if (normalized.contains("experience") || normalized.equals("internship") || normalized.equals("internships")) {
            return "experience";
        }
        if (normalized.equals("projects") || normalized.equals("key projects") || normalized.equals("academic projects")) {
            return "projects";
        }
        if (normalized.contains("certification") || normalized.equals("certificates") || normalized.equals("licenses")) {
            return "certifications";
        }
        if (normalized.equals("summary") || normalized.equals("professional summary") || normalized.equals("profile")) {
            return "summary";
        }
        if (normalized.equals("achievements") || normalized.equals("awards") || normalized.equals("contact")) {
            return normalized;
        }
        return null;
    }

    private String extractEmail(String text) {
        Matcher m = EMAIL_PATTERN.matcher(text);
        return m.find() ? m.group() : "";
    }

    private String extractPhone(List<String> lines) {
        int limit = Math.min(lines.size(), 30);
        for (int i = 0; i < limit; i++) {
            String line = lines.get(i);
            String digits = line.replaceAll("\\D", "");
            if (digits.length() >= 10 && digits.length() <= 13) {
                Matcher m = PHONE_PATTERN.matcher(line);
                if (m.find()) {
                    return m.group().trim();
                }
            }
        }
        return "";
    }

    private String extractCandidateName(List<String> lines, String email, String filename) {
        Set<String> skillWords = buildSkillWordSet();
        int limit = Math.min(lines.size(), 45);
        for (int i = 0; i < limit; i++) {
            String line = lines.get(i);
            if (isValidNameLine(line, skillWords)) {
                return formatName(line);
            }
        }
        if (filename != null && !filename.trim().isEmpty()) {
            String stem = filename.replaceAll("(?i)\\.pdf$", "")
                    .replaceAll("(?i)\\b(resume|cv|final|updated)\\b", "")
                    .replaceAll("[_\\-\\d()]+", " ")
                    .trim();
            if (stem.length() >= 2) {
                return formatName(stem);
            }
        }
        return email.isEmpty() ? "Candidate" : email.split("@")[0];
    }

    private boolean isValidNameLine(String line, Set<String> skillWords) {
        if (line.contains("@") || line.toLowerCase(Locale.ROOT).contains("http") || line.matches(".*\\d.*")) {
            return false;
        }
        if (line.matches(".*[,;:/+#•▪*].*") || classifyHeader(line) != null) {
            return false;
        }
        String[] words = line.replaceAll("[^A-Za-z.\\s]", " ").trim().split("\\s+");
        if (words.length < 2 || words.length > 4) {
            return false;
        }
        for (String w : words) {
            String lw = w.toLowerCase(Locale.ROOT).replace(".", "");
            if (NON_NAME_WORDS.contains(lw) || skillWords.contains(lw)) {
                return false;
            }
        }
        return true;
    }

    private Set<String> buildSkillWordSet() {
        Set<String> set = new LinkedHashSet<>();
        for (String s : CANONICAL_SKILLS) {
            for (String w : s.split("[\\s/&]+")) {
                if (w.length() >= 2) {
                    set.add(w.toLowerCase(Locale.ROOT));
                }
            }
        }
        return set;
    }

    private String formatName(String raw) {
        String[] parts = raw.trim().split("\\s+");
        StringBuilder sb = new StringBuilder();
        for (String part : parts) {
            if (sb.length() > 0) {
                sb.append(' ');
            }
            if (part.length() <= 1) {
                sb.append(part.toUpperCase(Locale.ROOT));
            } else {
                sb.append(Character.toUpperCase(part.charAt(0)))
                  .append(part.substring(1).toLowerCase(Locale.ROOT));
            }
        }
        return sb.toString();
    }

    private List<String> extractSkills(Map<String, List<String>> sections, String fullText) {
        Map<String, String> found = new LinkedHashMap<>();

        List<String> skillLines = sections.getOrDefault("skills", Collections.<String>emptyList());
        for (String line : skillLines) {
            String cleaned = line.replaceFirst("^[•▪●\\-*\\s]+", "");
            if (cleaned.contains(":")) {
                cleaned = cleaned.split(":", 2)[1];
            }
            cleaned = cleaned.replace("(", ",").replace(")", ",");
            for (String token : cleaned.split("[,|;/•▪●]+")) {
                String trimmed = token.trim();
                if (!trimmed.isEmpty() && trimmed.split("\\s+").length <= 4) {
                    addNormalizedSkill(found, trimmed);
                }
            }
        }

        for (String canonical : CANONICAL_SKILLS) {
            if (containsTerm(fullText, canonical)) {
                addNormalizedSkill(found, canonical);
            }
        }
        for (Map.Entry<String, String> entry : SKILL_ALIASES.entrySet()) {
            if (containsTerm(fullText, entry.getKey())) {
                addNormalizedSkill(found, entry.getValue());
            }
        }

        return new ArrayList<>(found.values());
    }

    private void addNormalizedSkill(Map<String, String> found, String raw) {
        String norm = normalizeSkill(raw);
        if (norm.isEmpty() || norm.length() > 45) {
            return;
        }
        String key = norm.toLowerCase(Locale.ROOT);
        if (!found.containsKey(key)) {
            found.put(key, norm);
        }
    }

    public static boolean containsTerm(String text, String term) {
        String escaped = Pattern.quote(term);
        Pattern pattern = Pattern.compile("(?<![A-Za-z0-9+#.])" + escaped + "(?![A-Za-z0-9+#.])", Pattern.CASE_INSENSITIVE);
        return pattern.matcher(text).find();
    }

    private List<String> extractQualifications(Map<String, List<String>> sections, List<String> allLines) {
        Set<String> result = new LinkedHashSet<>();
        List<String> eduLines = sections.getOrDefault("education", Collections.<String>emptyList());
        List<String> source = eduLines.isEmpty() ? allLines : eduLines;

        for (String line : source) {
            String lower = line.toLowerCase(Locale.ROOT);
            if (lower.startsWith("favorite courses") || lower.startsWith("coursework")) {
                continue;
            }
            if (!eduLines.isEmpty() || containsAny(lower, DEGREE_KEYWORDS)) {
                result.add(line);
            }
        }
        return new ArrayList<>(result);
    }

    private List<String> extractExperienceItems(List<String> expLines, List<String> projLines) {
        List<String> items = new ArrayList<>();
        for (String line : expLines) {
            String cleaned = line.replaceFirst("^[•▪●\\-*\\s]+", "").trim();
            if (!cleaned.isEmpty()) {
                items.add(cleaned);
            }
        }
        for (String line : projLines) {
            String cleaned = line.replaceFirst("^[•▪●\\-*\\s]+", "").trim();
            if (!cleaned.isEmpty() && items.size() < 12) {
                items.add(cleaned);
            }
        }
        return items;
    }

    private double estimateExperienceYears(List<String> expLines, List<String> summaryLines) {
        double total = 0.0;
        String expBlock = String.join("\n", expLines);

        Matcher monthMatcher = MONTHS_PATTERN.matcher(expBlock);
        while (monthMatcher.find()) {
            int months = Integer.parseInt(monthMatcher.group(1));
            if (months >= 1 && months <= 120) {
                total += months / 12.0;
            }
        }

        Matcher yearRangeMatcher = YEAR_RANGE_PATTERN.matcher(expBlock);
        while (yearRangeMatcher.find()) {
            int start = Integer.parseInt(yearRangeMatcher.group(1));
            String endRaw = yearRangeMatcher.group(2).toLowerCase(Locale.ROOT);
            int end = (endRaw.equals("present") || endRaw.equals("current") || endRaw.equals("now"))
                    ? 2026
                    : Integer.parseInt(endRaw);
            if (start <= end && (end - start) <= 30) {
                total += Math.max(0.5, (double) (end - start));
            }
        }

        String explicitBlock = expBlock + "\n" + String.join("\n", summaryLines);
        double explicitMax = 0.0;
        Matcher expMatcher = EXPLICIT_YEARS_PATTERN.matcher(explicitBlock);
        while (expMatcher.find()) {
            double val = Double.parseDouble(expMatcher.group(1));
            if (val > explicitMax && val <= 40.0) {
                explicitMax = val;
            }
        }

        double best = Math.max(total, explicitMax);
        return Math.round(Math.min(best, 40.0) * 10.0) / 10.0;
    }

    private List<String> extractCertifications(Map<String, List<String>> sections, List<String> allLines) {
        Set<String> certs = new LinkedHashSet<>();
        for (String line : sections.getOrDefault("certifications", Collections.<String>emptyList())) {
            String cleaned = line.replaceFirst("^[•▪●\\-*\\s]+", "").trim();
            if (!cleaned.isEmpty()) {
                certs.add(cleaned);
            }
        }
        if (certs.isEmpty()) {
            for (String line : allLines) {
                String lower = line.toLowerCase(Locale.ROOT);
                if (containsAny(lower, CERT_KEYWORDS) && !lower.contains("university") && !lower.contains("school")) {
                    certs.add(line.replaceFirst("^[•▪●\\-*\\s]+", "").trim());
                }
            }
        }
        return new ArrayList<>(certs);
    }

    private boolean containsAny(String textLower, List<String> keywords) {
        for (String kw : keywords) {
            if (textLower.contains(kw)) {
                return true;
            }
        }
        return false;
    }
}
