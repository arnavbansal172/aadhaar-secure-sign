export type DocumentType = 'COURT_ORDER' | 'FIR' | 'AGREEMENT' | 'GENERIC';

export interface ValidationResult {
    isValid: boolean;
    detectedType: DocumentType;
    issues: string[];
}

/**
 * Validates document metadata and structure based on the claimed type.
 * In a real implementation, this would parse file headers or content.
 */
export async function validateDocumentType(file: File, claimedType: DocumentType): Promise<ValidationResult> {
    const issues: string[] = [];
    const fileName = file.name.toUpperCase();

    // 1. Mock Content Analysis based on Filename keywords
    let detectedType: DocumentType = 'GENERIC';

    if (fileName.includes('COURT') || fileName.includes('ORDER') || fileName.includes('JUDGMENT')) {
        detectedType = 'COURT_ORDER';
    } else if (fileName.includes('FIR') || fileName.includes('POLICE')) {
        detectedType = 'FIR';
    } else if (fileName.includes('AGREEMENT') || fileName.includes('CONTRACT')) {
        detectedType = 'AGREEMENT';
    }

    // 2. Cross-Verification
    if (claimedType !== 'GENERIC' && detectedType !== claimedType) {
        issues.push(`Document content appears to be ${detectedType}, but you selected ${claimedType}.`);
    }

    // 3. Size and Type Restrictions per Doc Type
    if (claimedType === 'COURT_ORDER' && file.size < 1024) {
        issues.push("Court orders seem too small to be valid.");
    }

    return {
        isValid: issues.length === 0,
        detectedType,
        issues
    };
}
