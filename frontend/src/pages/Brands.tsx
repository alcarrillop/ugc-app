import { useEffect, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import api from "../lib/api";
import type { Brand } from "../lib/types";

export default function Brands() {
  const [brands, setBrands] = useState<Brand[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: "", description: "", website: "", tone: "", target_audience: "" });

  useEffect(() => {
    loadBrands();
  }, []);

  const loadBrands = () => api.get("/brands/").then((r) => setBrands(r.data));

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post("/brands/", form);
    setForm({ name: "", description: "", website: "", tone: "", target_audience: "" });
    setShowForm(false);
    loadBrands();
  };

  const handleDelete = async (id: number) => {
    if (!confirm("¿Eliminar esta marca?")) return;
    await api.delete(`/brands/${id}`);
    loadBrands();
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Marcas</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg"
        >
          <Plus className="w-4 h-4" />
          Nueva marca
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} className="bg-gray-900 border border-gray-800 rounded-xl p-6 mb-6 space-y-4">
          <input
            type="text"
            placeholder="Nombre de la marca"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            required
            className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-purple-500"
          />
          <textarea
            placeholder="Descripción"
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            rows={3}
            className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-purple-500"
          />
          <div className="grid grid-cols-2 gap-4">
            <input
              type="text"
              placeholder="Website"
              value={form.website}
              onChange={(e) => setForm({ ...form, website: e.target.value })}
              className="px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-purple-500"
            />
            <select
              value={form.tone}
              onChange={(e) => setForm({ ...form, tone: e.target.value })}
              className="px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-purple-500"
            >
              <option value="">Tono de marca</option>
              <option value="casual">Casual</option>
              <option value="profesional">Profesional</option>
              <option value="divertido">Divertido</option>
              <option value="elegante">Elegante</option>
              <option value="juvenil">Juvenil</option>
            </select>
          </div>
          <textarea
            placeholder="Audiencia objetivo"
            value={form.target_audience}
            onChange={(e) => setForm({ ...form, target_audience: e.target.value })}
            rows={2}
            className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-purple-500"
          />
          <button type="submit" className="px-6 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg">
            Crear marca
          </button>
        </form>
      )}

      <div className="space-y-3">
        {brands.map((brand) => (
          <div key={brand.id} className="flex items-center justify-between bg-gray-900 border border-gray-800 rounded-xl p-5">
            <div>
              <h3 className="font-medium text-lg">{brand.name}</h3>
              <p className="text-gray-400 text-sm mt-1">{brand.description}</p>
              <div className="flex gap-3 mt-2 text-xs text-gray-500">
                {brand.tone && <span className="bg-gray-800 px-2 py-1 rounded">{brand.tone}</span>}
                {brand.website && <span>{brand.website}</span>}
              </div>
            </div>
            <button onClick={() => handleDelete(brand.id)} className="text-gray-500 hover:text-red-400">
              <Trash2 className="w-4 h-4" />
            </button>
          </div>
        ))}
        {brands.length === 0 && (
          <p className="text-gray-500 text-center py-8">No hay marcas aún. Crea tu primera marca.</p>
        )}
      </div>
    </div>
  );
}
