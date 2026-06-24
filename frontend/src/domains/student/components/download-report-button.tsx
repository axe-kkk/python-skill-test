import * as React from 'react';
import { Download } from '@mui/icons-material';
import { LoadingButton } from '@mui/lab';
import { toast } from 'react-toastify';

const REPORT_SERVICE_URL = import.meta.env.VITE_REPORT_SERVICE_URL || 'http://localhost:8000';

type Props = {
  studentId?: string;
};

export const DownloadReportButton: React.FC<Props> = ({ studentId }) => {
  const [isDownloading, setIsDownloading] = React.useState(false);

  const handleDownload = async () => {
    if (!studentId) return;
    setIsDownloading(true);
    try {
      const response = await fetch(`${REPORT_SERVICE_URL}/api/v1/students/${studentId}/report`);
      if (!response.ok) {
        let message = `Failed to generate report (HTTP ${response.status})`;
        try {
          const body = await response.json();
          if (body?.detail) message = body.detail;
        } catch {
          /* response had no JSON body */
        }
        throw new Error(message);
      }

      const blob = await response.blob();
      const objectUrl = URL.createObjectURL(blob);
      const anchor = document.createElement('a');
      anchor.href = objectUrl;
      anchor.download = `student-${studentId}-report.pdf`;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      URL.revokeObjectURL(objectUrl);
      toast.success('Report downloaded');
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : 'Unable to reach the report service'
      );
    } finally {
      setIsDownloading(false);
    }
  };

  return (
    <LoadingButton
      onClick={handleDownload}
      loading={isDownloading}
      loadingPosition='start'
      startIcon={<Download />}
      variant='contained'
      size='small'
      disabled={!studentId}
    >
      Download PDF Report
    </LoadingButton>
  );
};
