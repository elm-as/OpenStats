import { baseApi } from '../baseApi';

export type ReportFormat = 'pdf' | 'docx' | 'memoire' | 'html';

export interface ReportFigure {
  id: string;
  caption: string;
  note: string;
}

export interface ReportPreview {
  html: string;
  title: string;
  sections: string[];
}

/** Rapport d'analyse : aperçu, graphiques ajoutés par l'utilisateur, export. */
export const reportEndpoints = baseApi.injectEndpoints({
  endpoints: builder => ({
    getReportPreview: builder.query<ReportPreview, { id: string; title?: string }>({
      query: ({ id, title }) => ({ url: `/datasets/${id}/report/preview`, method: 'POST', body: title ? { title } : {} }),
      providesTags: (_r, _e, { id }) => [{ type: 'Report', id }],
    }),
    listReportFigures: builder.query<{ figures: ReportFigure[] }, string>({
      query: id => `/datasets/${id}/report/figures`,
      providesTags: (_r, _e, id) => [{ type: 'Report', id }],
    }),
    addReportFigure: builder.mutation<ReportFigure, { id: string; caption: string; png: string; note?: string }>({
      query: ({ id, ...body }) => ({ url: `/datasets/${id}/report/figures`, method: 'POST', body }),
      invalidatesTags: (_r, _e, { id }) => [{ type: 'Report', id }],
    }),
    removeReportFigure: builder.mutation<{ deleted: string }, { id: string; figureId: string }>({
      query: ({ id, figureId }) => ({ url: `/datasets/${id}/report/figures/${figureId}`, method: 'DELETE' }),
      invalidatesTags: (_r, _e, { id }) => [{ type: 'Report', id }],
    }),
    downloadReport: builder.mutation<Blob, { id: string; format: ReportFormat; title?: string }>({
      query: ({ id, format, title }) => ({
        url: `/datasets/${id}/report/professional/${format}`,
        method: 'POST',
        body: title ? { title } : {},
        responseHandler: response => response.blob(),
      }),
    }),
  }),
});

export const {
  useGetReportPreviewQuery,
  useListReportFiguresQuery,
  useAddReportFigureMutation,
  useRemoveReportFigureMutation,
  useDownloadReportMutation,
} = reportEndpoints;
