using UnityEngine;

namespace Samurai
{
    public class CameraFollow : MonoBehaviour
    {
        public Transform target;
        public Vector2 mapMin, mapMax;
        public float smooth = 10f;
        public int pixelsPerUnit = 16;
        Vector3 pos;

        void Start() { if (target) pos = new Vector3(target.position.x, target.position.y, -10); }

        void LateUpdate()
        {
            if (!target) return;
            var cam = GetComponent<Camera>();
            Vector3 want = new Vector3(target.position.x, target.position.y + 0.5f, -10);
            pos = Vector3.Lerp(pos, want, 1 - Mathf.Exp(-smooth * Time.deltaTime));
            float h = cam.orthographicSize, w = h * cam.aspect;
            float x = Mathf.Clamp(pos.x, mapMin.x + w, Mathf.Max(mapMin.x + w, mapMax.x - w));
            float y = Mathf.Clamp(pos.y, mapMin.y + h, Mathf.Max(mapMin.y + h, mapMax.y - h));
            // aligné sur la grille de pixels pour un rendu net
            x = Mathf.Round(x * pixelsPerUnit) / pixelsPerUnit;
            y = Mathf.Round(y * pixelsPerUnit) / pixelsPerUnit;
            transform.position = new Vector3(x, y, -10);
        }
    }
}
