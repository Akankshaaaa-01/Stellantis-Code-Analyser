import { useMemo } from 'react';
import { ReactFlow, Background, Controls } from '@xyflow/react';
import type { Node, Edge } from '@xyflow/react';
import '@xyflow/react/dist/style.css';

interface DependencyGraphProps {
  graphData: {
    nodes: { id: string; type?: string; orphan?: boolean }[];
    edges: { source: string; target: string }[];
  };
  changedFiles: string[];
  affectedFiles?: string[];
}

export default function DependencyGraph({ graphData, changedFiles, affectedFiles = [] }: DependencyGraphProps) {
  const { nodes, edges } = useMemo(() => {
    const changedSet = new Set(changedFiles);
    const affectedSet = new Set(affectedFiles);

    const flowNodes: Node[] = graphData.nodes.map((n, i) => {
      const isChanged = changedSet.has(n.id);
      const isAffected = affectedSet.has(n.id) && !isChanged;

      let background = '#1e293b';
      let border = '1px solid #334155';
      let boxShadow = 'none';

      if (isChanged) {
        background = '#f43f5e';
        border = '2px solid #fda4af';
        boxShadow = '0 0 15px rgba(244, 63, 94, 0.4)';
      } else if (isAffected) {
        background = '#7c3aed';
        border = '2px solid #a78bfa';
        boxShadow = '0 0 12px rgba(124, 58, 237, 0.35)';
      }

      const label = n.id.split('/').slice(-2).join('/') || n.id;

      return {
        id: n.id,
        position: { x: (i % 4) * 220, y: Math.floor(i / 4) * 130 },
        data: { label },
        style: {
          background,
          color: '#f8fafc',
          border,
          borderRadius: '8px',
          padding: '10px',
          fontSize: '11px',
          maxWidth: '180px',
          boxShadow,
        },
      };
    });

    const flowEdges: Edge[] = graphData.edges.map((e, i) => ({
      id: `e${i}-${e.source}-${e.target}`,
      source: e.source,
      target: e.target,
      animated: true,
      style: { stroke: '#475569' },
    }));

    return { nodes: flowNodes, edges: flowEdges };
  }, [graphData, changedFiles, affectedFiles]);

  if (nodes.length === 0) {
    return (
      <div className="w-full h-full flex items-center justify-center text-slate-500 text-sm">
        No dependency connections found for changed Python files.
      </div>
    );
  }

  return (
    <div className="w-full h-full">
      <ReactFlow nodes={nodes} edges={edges} fitView>
        <Background color="#334155" gap={16} />
        <Controls className="bg-slate-800 border-slate-700 fill-slate-200" />
      </ReactFlow>
    </div>
  );
}
