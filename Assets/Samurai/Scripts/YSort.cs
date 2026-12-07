using UnityEngine;

namespace Samurai
{
    /// <summary>Plus l'objet est bas à l'écran, plus il est dessiné devant.</summary>
    [ExecuteAlways]
    public class YSort : MonoBehaviour
    {
        public int offset;
        public bool isStatic;
        SpriteRenderer sr;

        void OnEnable() { sr = GetComponent<SpriteRenderer>(); Apply(); }
        void LateUpdate() { if (!isStatic || !Application.isPlaying) Apply(); }
        void Apply()
        {
            if (sr == null) return;
            sr.sortingOrder = Mathf.RoundToInt(-transform.position.y * 32f) + offset;
        }
    }
}
